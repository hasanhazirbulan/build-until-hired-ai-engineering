"""Regression coverage for budgets, validation, ranking, and durable resume."""

import pandas as pd
import pytest

from ai_engineering.tunelab import optimizer as tune
from src.modelbench.experiment import demo_data


@pytest.fixture(scope="module")
def frame():
    return demo_data().iloc[:160]


@pytest.fixture
def config():
    return tune.Config("churn", "yes", "Logistic regression", budget=2, folds=2)


@pytest.mark.parametrize("field,value", [
    ("estimator", "invalid"), ("budget", 0), ("budget", 31), ("budget", True),
    ("folds", 1), ("folds", 11), ("folds", 2.5), ("seed", -1), ("seed", 2**32),
    ("seed", True), ("prune", 1),
])
def test_config_rejects_invalid_inputs(field, value):
    options = dict(target="churn", positive="yes")
    options[field] = value
    with pytest.raises(ValueError):
        tune.Config(**options).validate()


@pytest.mark.parametrize("model,seed", [
    (model, seed) for model in tune.SPACES for seed in (0, 1, 42, 100)
])
def test_grid_random_have_distinct_candidates_and_shared_space(model, seed):
    plan = tune.candidates(tune.Config("churn", "yes", model, seed=seed))
    assert len(plan["Grid"]) >= 30
    one, two = ({tune.canonical(item) for item in plan[name]} for name in ("Grid", "Random"))
    assert one == two and len(one) == len(plan["Grid"])
    assert plan == tune.candidates(tune.Config("churn", "yes", model, seed=seed))


@pytest.mark.parametrize("problem", [
    "missing_target", "missing_value", "single_class", "too_rare", "bad_positive",
    "no_features", "duplicate_header", "infinite", "too_many_folds",
])
def test_prepare_rejects_bad_datasets(frame, problem):
    data = frame.copy()
    options = dict(target="churn", positive="yes")
    if problem == "missing_target":
        options["target"] = "unknown"
    elif problem == "missing_value":
        data.loc[data.index[0], "churn"] = None
    elif problem in {"single_class", "too_rare", "too_many_folds"}:
        data["churn"] = "no"
        count = {"single_class": 0, "too_rare": 1, "too_many_folds": 3}[problem]
        data.loc[data.index[:count], "churn"] = "yes"
    elif problem == "bad_positive":
        options["positive"] = "absent"
    elif problem == "no_features":
        data = data[["churn"]]
    elif problem == "duplicate_header":
        data.columns = ["duplicate", "duplicate", *list(data.columns[2:])]
    else:
        data.loc[data.index[0], "activity"] = float("inf")
    with pytest.raises(ValueError):
        tune.prepare(data, tune.Config(**options))


@pytest.mark.parametrize("status", ["complete", "failed", "pruned"])
def test_tpe_replays_trial_status(status, config):
    trial, settings = tune.tpe_trial(config, [])
    history = [dict(params=settings, status=status, f1=.5 if status == "complete" else None,
                    fold_f1=[.5] if status != "failed" else [])]
    next_trial, next_settings = tune.tpe_trial(config, history)
    assert trial.number == 0 and next_trial.number == 1
    assert set(settings) == set(next_settings)


@pytest.mark.parametrize("value", [0, -1, 1.5, True])
def test_trial_checkpoint_limit(frame, config, tmp_path, value):
    with pytest.raises(ValueError):
        tune.optimize(frame, config, tmp_path / "tune.db", max_new=value)


def test_resume_is_deterministic_and_idempotent(frame, config, tmp_path):
    path = tmp_path / "tune.db"
    first = tune.optimize(frame, config, path, max_new=2)
    assert first["holdout"] is None and not first["complete"]
    assert sum(row["attempts"] for row in first["summaries"].values()) == 2
    resumed = tune.optimize(frame, config, path, resume_id=first["id"])
    direct = tune.optimize(frame, config, tmp_path / "direct.db")
    assert resumed["complete"] and resumed["holdout"] == direct["holdout"]
    assert all(len(items) == config.budget for items in resumed["trials"].values())
    for name, rows in resumed["trials"].items():
        assert [item["params"] for item in rows] == [item["params"] for item in direct["trials"][name]]
    assert tune.optimize(frame, config, path) == resumed
    assert tune.list_studies(path)[0]["complete"]


def test_resume_checks_fingerprint(frame, config, tmp_path):
    path = tmp_path / "tune.db"
    first = tune.optimize(frame, config, path, max_new=1)
    modified = frame.copy()
    modified.loc[modified.index[0], "activity"] += 1
    with pytest.raises(ValueError, match="same dataset"):
        tune.optimize(modified, config, path, resume_id=first["id"])


def test_resume_rejects_missing_study(frame, config, tmp_path):
    first = tune.optimize(frame, config, tmp_path / "one.db", max_new=1)
    with pytest.raises(ValueError, match="does not exist"):
        tune.optimize(frame, config, tmp_path / "two.db", resume_id=first["id"])


def test_splits_exclude_holdout_from_every_fold(frame, config):
    _, _, train, holdout, folds = tune.prepare(frame, config)
    assert not set(train) & set(holdout)
    for fit, validation in folds:
        assert not set(train[fit]) & set(train[validation])
        assert set(train[fit]) | set(train[validation]) == set(train)


def test_best_trial_ignores_failures():
    assert tune.best_trial([{"status": "failed", "f1": None}]) is None
    assert tune.best_trial([{"status": "pruned", "f1": None},
                            {"status": "complete", "f1": .7}])["f1"] == .7


def test_registry_is_empty_before_creation(tmp_path):
    assert tune.list_studies(tmp_path / "new.db") == []


def test_failure_is_recorded_and_can_resume(frame, config, tmp_path, monkeypatch):
    def broken(*args, **kwargs):
        raise ValueError("broken trial")

    with monkeypatch.context() as patch:
        patch.setattr(tune, "evaluate", broken)
        first = tune.optimize(frame, config, tmp_path / "tune.db", max_new=1)
    assert first["trials"]["Grid"][0]["status"] == "failed"
    assert first["trials"]["Grid"][0]["error"] == "broken trial"
    final = tune.optimize(frame, config, tmp_path / "tune.db", resume_id=first["id"])
    assert final["holdout"] is not None


def test_streamlit_checkpoints_then_resumes(tmp_path, monkeypatch):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("TUNELAB_DB", str(tmp_path / "ui.db"))
    path = Path(__file__).resolve().parents[2] / "apps/tunelab/app.py"
    app = AppTest.from_file(path).run(timeout=20)
    next(widget for widget in app.selectbox if widget.label == "Estimator").select("Logistic regression")
    next(widget for widget in app.slider if widget.label == "Attempts per strategy").set_value(1)
    next(widget for widget in app.slider if widget.label == "Stratified folds").set_value(2)
    app.number_input[0].set_value(1)
    app.button[0].click().run(timeout=20)
    assert not app.exception and not app.session_state.report["complete"]
    study_id = app.session_state.report["id"]
    app.run(timeout=20)
    next(widget for widget in app.selectbox if widget.label == "Saved study").select(study_id).run(timeout=20)
    app.number_input[0].set_value(2)
    app.button[0].click().run(timeout=20)
    assert not app.exception and app.session_state.report["holdout"]["rows"] == 200
