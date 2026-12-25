"""Budgeted, resumable hyperparameter search over shared training folds."""

from contextlib import closing
from dataclasses import asdict, dataclass
from hashlib import sha256
from importlib.metadata import version
from itertools import product
import json
from pathlib import Path
import sqlite3
from time import perf_counter

import numpy as np
import optuna
from optuna.trial import TrialState
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, train_test_split

from src.modelbench.experiment import make_pipeline, scores
from src.pricelens.studio import normalize_features

SPACES = {
    "Random forest": {
        "n_estimators": (20, 40, 60, 80, 100),
        "max_depth": (3, 5, 8),
        "min_samples_leaf": (1, 4, 8),
    },
    "Logistic regression": {
        "C": (0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0),
        "class_weight": (None, "balanced"),
        "fit_intercept": (True, False),
    },
}
STRATEGIES = ("Grid", "Random", "Optuna TPE")


@dataclass(frozen=True)
class Config:
    target: str
    positive: str
    estimator: str = "Random forest"
    budget: int = 30
    folds: int = 5
    seed: int = 42
    prune: bool = False

    def validate(self):
        if self.estimator not in SPACES:
            raise ValueError("Choose a supported estimator.")
        if type(self.budget) is not int or not 1 <= self.budget <= 30:
            raise ValueError("Use a budget of 1–30 trials per strategy.")
        if type(self.folds) is not int or not 2 <= self.folds <= 10:
            raise ValueError("Use 2–10 stratified folds.")
        if type(self.seed) is not int or not 0 <= self.seed <= 2**32-1:
            raise ValueError("Use a 32-bit unsigned integer seed.")
        if type(self.prune) is not bool:
            raise ValueError("Pruning must be enabled or disabled.")


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def open_registry(path):
    db = sqlite3.connect(path, timeout=30)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS tunelab_studies (
            id TEXT PRIMARY KEY, manifest TEXT NOT NULL, result TEXT
        );
        CREATE TABLE IF NOT EXISTS tunelab_trials (
            study TEXT NOT NULL, strategy TEXT NOT NULL, number INTEGER NOT NULL,
            payload TEXT NOT NULL, PRIMARY KEY(study, strategy, number),
            FOREIGN KEY(study) REFERENCES tunelab_studies(id)
        );
    """)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def list_studies(path):
    if not Path(path).exists():
        return []
    with closing(open_registry(path)) as db:
        return [dict(id=key, manifest=json.loads(manifest), complete=result is not None)
                for key, manifest, result in db.execute(
                    "SELECT id, manifest, result FROM tunelab_studies ORDER BY rowid DESC")]


def load_trials(db, key):
    result = {strategy: [] for strategy in STRATEGIES}
    for strategy, payload in db.execute(
        "SELECT strategy, payload FROM tunelab_trials WHERE study=? ORDER BY strategy, number", (key,)
    ):
        result[strategy].append(json.loads(payload))
    return result


def prepare(frame, config):
    config.validate()
    if not frame.columns.is_unique or config.target not in frame or frame[config.target].isna().any():
        raise ValueError("Choose a complete target in a dataset with unique columns.")
    labels = frame[config.target].astype(str)
    if labels.nunique() != 2 or config.positive not in set(labels) or len(frame.columns) < 2:
        raise ValueError("Choose a binary target, positive label, and at least one feature.")
    y = (labels == config.positive).astype(int).to_numpy()
    if np.bincount(y).min() < 2:
        raise ValueError("Both classes need at least two rows.")
    x = normalize_features(frame.drop(columns=config.target))
    train, holdout = train_test_split(np.arange(len(frame)), test_size=0.2,
                                      stratify=y, random_state=config.seed)
    if np.bincount(y[train], minlength=2).min() < config.folds or len(set(y[holdout])) != 2:
        raise ValueError("Each class must appear in every validation fold and the holdout.")
    folds = list(StratifiedKFold(config.folds, shuffle=True, random_state=config.seed).split(train, y[train]))
    return x, y, train, holdout, folds


def build_pipeline(frame, config, params):
    return make_pipeline(frame, config.estimator, config.seed).set_params(
        **{f"classifier__{key}": value for key, value in params.items()})


def evaluate(x, y, train, folds, config, params, trial=None):
    values = []
    for step, (fit, validation) in enumerate(folds):
        fit_index, validation_index = train[fit], train[validation]
        model = build_pipeline(x.iloc[fit_index], config, params)
        model.fit(x.iloc[fit_index], y[fit_index])
        values.append(float(f1_score(y[validation_index], model.predict(x.iloc[validation_index]),
                                     zero_division=0)))
        if trial is not None:
            trial.report(float(np.mean(values)), step)
            if trial.should_prune():
                return values, "pruned"
    return values, "complete"


def candidates(config):
    space = SPACES[config.estimator]
    grid = [dict(zip(space, values, strict=True)) for values in product(*space.values())]
    random = np.random.default_rng(config.seed).permutation(len(grid))
    return {"Grid": grid, "Random": [grid[index] for index in random]}


def replay_study(config, history):
    space = SPACES[config.estimator]
    distributions = {name: optuna.distributions.CategoricalDistribution(values)
                     for name, values in space.items()}
    pruner = optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=1) if config.prune else optuna.pruners.NopPruner()
    study = optuna.create_study(direction="maximize",
                               sampler=optuna.samplers.TPESampler(seed=(config.seed + len(history)) % 2**32),
                               pruner=pruner)
    for item in history:
        state = {"complete": TrialState.COMPLETE, "failed": TrialState.FAIL,
                 "pruned": TrialState.PRUNED}[item["status"]]
        study.add_trial(optuna.trial.create_trial(
            params=item["params"], distributions=distributions, value=item["f1"], state=state,
            intermediate_values={i: float(np.mean(item["fold_f1"][:i+1]))
                                 for i in range(len(item["fold_f1"]))},
        ))
    return study


def tpe_trial(config, history):
    space = SPACES[config.estimator]
    trial = replay_study(config, history).ask()
    return trial, {name: trial.suggest_categorical(name, values) for name, values in space.items()}


def best_trial(history):
    completed = [item for item in history if item["status"] == "complete"]
    return max(completed, key=lambda item: item["f1"], default=None)


def optimize(frame, config, path, *, resume_id=None, max_new=None):
    if max_new is not None and (type(max_new) is not int or max_new < 1):
        raise ValueError("New-trial limit must be a positive integer.")
    x, y, train, holdout, folds = prepare(frame, config)
    manifest = dict(config=asdict(config), fingerprint=sha256(frame.to_csv(index=False).encode()).hexdigest(),
                    versions={package: version(package) for package in ("scikit-learn", "numpy", "pandas", "optuna")},
                    protocol=1)
    payload = canonical(manifest)
    key = sha256(payload.encode()).hexdigest()[:24]
    if resume_id is not None and resume_id != key:
        raise ValueError("Resume requires the same dataset, configuration, and dependency versions.")
    plans = candidates(config)
    with closing(open_registry(path)) as db:
        if resume_id is not None and not db.execute("SELECT 1 FROM tunelab_studies WHERE id=?", (key,)).fetchone():
            raise ValueError("Study does not exist.")
        with db:
            db.execute("INSERT OR IGNORE INTO tunelab_studies VALUES (?, ?, NULL)", (key, payload))
        stored_manifest, saved = db.execute(
            "SELECT manifest, result FROM tunelab_studies WHERE id=?", (key,)).fetchone()
        if stored_manifest != payload:
            raise ValueError("Study ID matches a different experiment.")
        if saved:
            return json.loads(saved)

        remaining = max_new if max_new is not None else config.budget * len(STRATEGIES)
        for _ in range(remaining):
            history = load_trials(db, key)
            strategy = min(STRATEGIES, key=lambda name: len(history[name]))
            prior = history[strategy]
            if len(prior) == config.budget:
                break
            if strategy == "Optuna TPE":
                trial, params = tpe_trial(config, prior)
            else:
                trial, params = None, plans[strategy][len(prior)]
            start = perf_counter()
            error_message = None
            try:
                values, status = evaluate(x, y, train, folds, config, params, trial)
                metric = float(np.mean(values)) if status == "complete" else None
            except (ValueError, ArithmeticError) as error:
                values, status, metric = [], "failed", None
                error_message = str(error)
            item = dict(number=len(prior)+1, params=params, fold_f1=values, status=status, f1=metric,
                        duration_seconds=perf_counter()-start, error=error_message)
            with db:
                db.execute("INSERT OR IGNORE INTO tunelab_trials VALUES (?, ?, ?, ?)",
                           (key, strategy, item["number"], canonical(item)))

        history = load_trials(db, key)
        complete = all(len(items) == config.budget for items in history.values())
        summaries = {name: dict(best=best_trial(items), attempts=len(items),
                                seconds=sum(row["duration_seconds"] for row in items))
                     for name, items in history.items()}
        report = dict(id=key, manifest=manifest, complete=complete, summaries=summaries,
                      trials=history, baseline=None, winner=None, holdout=None, parameter_importance={})
        if complete:
            tpe_complete = [row for row in history["Optuna TPE"] if row["status"] == "complete"]
            if len(tpe_complete) >= 5 and len({row["f1"] for row in tpe_complete}) > 1:
                try:
                    report["parameter_importance"] = optuna.importance.get_param_importances(
                        replay_study(config, tpe_complete),
                        evaluator=optuna.importance.FanovaImportanceEvaluator(seed=config.seed))
                except (ValueError, RuntimeError):
                    # The estimator can be undefined for a nearly constant search trace.
                    pass
            base_scores, _ = evaluate(x, y, train, folds, config, {})
            report["baseline"] = float(np.mean(base_scores))
            eligible = [name for name in STRATEGIES if summaries[name]["best"]]
            if eligible:
                winner = max(eligible, key=lambda name: summaries[name]["best"]["f1"])
                params = summaries[winner]["best"]["params"]
                model = build_pipeline(x.iloc[train], config, params).fit(x.iloc[train], y[train])
                probability = model.predict_proba(x.iloc[holdout])[:, 1]
                report["winner"] = winner
                report["holdout"] = dict(**scores(y[holdout], probability), rows=len(holdout),
                                         confusion_matrix=confusion_matrix(y[holdout], probability >= 0.5,
                                                                           labels=[0, 1]).tolist())
            with db:
                db.execute("UPDATE tunelab_studies SET result=? WHERE id=?", (canonical(report), key))
        return report
