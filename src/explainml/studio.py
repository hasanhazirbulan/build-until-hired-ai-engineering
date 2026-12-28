"""Explain local tabular models with held-out importance, SHAP, and scenario analysis."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.pricelens.studio import demo_data as prices, normalize_features, preprocessing
from src.modelbench.experiment import demo_data as churn

MODELS = {
    "Logistic regression": ("classification", lambda: LogisticRegression(max_iter=1000, random_state=42)),
    "Random forest classifier": ("classification", lambda: RandomForestClassifier(n_estimators=60, random_state=42)),
    "Gradient boosting": ("classification", lambda: GradientBoostingClassifier(random_state=42)),
    "Ridge": ("regression", lambda: Ridge()),
    "Random forest regressor": ("regression", lambda: RandomForestRegressor(n_estimators=60, random_state=42)),
}


@dataclass
class Study:
    model: Pipeline
    name: str
    task: str
    train: pd.DataFrame
    holdout: pd.DataFrame
    labels: np.ndarray
    target: str
    positive: str | None
    metrics: dict

    def predict(self, frame):
        if self.task == "classification":
            return self.model.predict_proba(frame)[:, 1]
        return self.model.predict(frame)


def demo_data(task):
    if task == "classification":
        return churn(), "churn", "yes"
    if task == "regression":
        return prices(), "price", None
    raise ValueError("Unknown task.")


def train(frame, target, name, positive=None):
    if name not in MODELS or not frame.columns.is_unique or target not in frame:
        raise ValueError("Choose a supported estimator and a target in a table with unique columns.")
    if not 40 <= len(frame) <= 5000 or not 1 <= len(frame.columns)-1 <= 20 or frame[target].isna().any():
        raise ValueError("Use 40–5,000 rows, 1–20 features, and a complete target.")
    task, factory = MODELS[name]
    x = normalize_features(frame.drop(columns=target))
    strata = None
    if task == "classification":
        labels = frame[target].astype(str)
        if labels.nunique() != 2 or positive not in set(labels):
            raise ValueError("Choose a binary target and a positive label.")
        y = (labels == positive).astype(int).to_numpy()
        if np.bincount(y, minlength=2).min() < 5:
            raise ValueError("Each class needs at least five rows.")
        strata = y
    else:
        y = pd.to_numeric(frame[target], errors="coerce").to_numpy(dtype=float, na_value=np.nan)
        if not np.isfinite(y).all() or len(set(y)) < 2:
            raise ValueError("Use a finite, varying numeric target.")
    fit, test = train_test_split(np.arange(len(x)), test_size=.2, stratify=strata, random_state=42)
    training, holdout = x.iloc[fit], x.iloc[test]
    model = Pipeline([("prep", preprocessing(training, dense=True)), ("model", factory())])
    model.fit(training, y[fit])
    prediction = model.predict(holdout)
    if task == "classification":
        probability = model.predict_proba(holdout)[:, 1]
        metrics = dict(f1=float(f1_score(y[test], prediction)), accuracy=float(accuracy_score(y[test], prediction)),
                       roc_auc=float(roc_auc_score(y[test], probability)))
    else:
        metrics = dict(mae=float(mean_absolute_error(y[test], prediction)), r2=float(r2_score(y[test], prediction)))
    return Study(model, name, task, training, holdout, y[test], target, positive, metrics)


def importance(study):
    scoring = "roc_auc" if study.task == "classification" else "neg_mean_absolute_error"
    result = permutation_importance(study.model, study.holdout, study.labels, scoring=scoring,
                                    n_repeats=5, random_state=42, n_jobs=1)
    return pd.DataFrame({"feature": study.train.columns, "mean_drop": result.importances_mean,
                         "std": result.importances_std}).sort_values("mean_drop", ascending=False)


def explain_row(study, index):
    import shap

    if type(index) is not int or not 0 <= index < len(study.holdout):
        raise ValueError("Choose a held-out row by position.")
    prep = study.model.named_steps["prep"]
    background = prep.transform(study.train.sample(n=min(20, len(study.train)), random_state=42))
    row = prep.transform(study.holdout.iloc[[index]])
    names = prep.get_feature_names_out().tolist()
    estimator = study.model.named_steps["model"]

    def output(values):
        return estimator.predict_proba(values)[:, 1] if study.task == "classification" else estimator.predict(values)

    explainer = shap.Explainer(output, background, algorithm="permutation", seed=42)
    explanation = explainer(row, max_evals=4*len(names)+2, silent=True)
    return dict(base=float(explanation.base_values[0]), prediction=float(output(row)[0]),
                contributions=dict(zip(names, map(float, explanation.values[0]), strict=True)))


def dependence(study, feature, *, steps=12, sample_size=25):
    if feature not in study.train.select_dtypes(include="number") or not 2 <= steps <= 50 or not 1 <= sample_size <= 100:
        raise ValueError("Choose a numeric feature, 2–50 grid points, and 1–100 reference rows.")
    observed = study.train[feature].dropna()
    if observed.nunique() < 2:
        raise ValueError("Choose a varying numeric training feature.")
    grid = np.linspace(*observed.quantile([.05, .95]), steps)
    base = study.holdout.sample(n=min(sample_size, len(study.holdout)), random_state=42)
    predictions = np.column_stack([study.predict(base.assign(**{feature: point})) for point in grid])
    return pd.DataFrame({"value": grid, "PDP": predictions.mean(axis=0),
                         **{f"ICE {i+1}": values for i, values in enumerate(predictions)}})


def what_if(study, index, changes):
    if type(index) is not int or not 0 <= index < len(study.holdout):
        raise ValueError("Choose a valid held-out row.")
    if set(changes) - set(study.train):
        raise ValueError("Changes must refer to predictor columns.")
    original = study.holdout.iloc[[index]].copy()
    altered = original.copy()
    numeric = set(study.train.select_dtypes(include="number"))
    for column, value in changes.items():
        observed = study.train[column].dropna()
        if column in numeric:
            value = float(value)
            if not np.isfinite(value) or observed.empty or not observed.min() <= value <= observed.max():
                raise ValueError(f"{column} must stay inside its observed training range.")
            altered[column] = value
        else:
            if value not in set(observed):
                raise ValueError(f"{column} must use an observed training category.")
            altered[column] = value
    before, after = float(study.predict(original)[0]), float(study.predict(altered)[0])
    return dict(before=before, after=after, delta=after-before)


def model_card(study):
    return dict(model=study.name, task=study.task, target=study.target, positive_label=study.positive,
                training_rows=len(study.train), holdout_rows=len(study.holdout), seed=42,
                features=study.train.columns.tolist(), holdout_metrics=study.metrics,
                explanation_reference="Training background for SHAP; holdout rows for permutation and PDP/ICE.",
                limitations=["Model explanations describe associations rather than causal effects.",
                             "Correlated features can change importance estimates.",
                             "What-if scenarios may combine individually valid values into rare inputs."])
