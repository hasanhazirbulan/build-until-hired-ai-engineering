import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.modelbench.experiment import (
    MODELS, demo_data, export_csv, export_json, make_pipeline, read_csv, run_experiment, scores,
)


@pytest.fixture(scope="module")
def report():
    return run_experiment(demo_data(), "churn", "yes", MODELS)


@pytest.mark.parametrize("source", [
    b"", b"x" * 5_000_001, b"a,a\n1,2", b"a,b\n1", b"a,b\n1,2,3",
    b"a,\n1,2", b"x\n\xff", b'a\n"unfinished',
])
def test_reject_bad_csv(source):
    with pytest.raises(ValueError):
        read_csv(source)


def test_quoted_multiline_csv():
    assert read_csv(b'a,b\n"one\ntwo",3\n').iloc[0, 0] == "one\ntwo"


@pytest.mark.parametrize("options", [
    {"target": "absent"}, {"positive": "maybe"}, {"models": []}, {"models": ["unknown"]},
    {"folds": 1}, {"folds": 11}, {"test_size": 0.9},
    {"excluded": ["activity", "tenure", "spend", "support", "visits", "channel"]},
])
def test_reject_invalid_settings(options):
    parameters = dict(target="churn", positive="yes", models=["Dummy baseline"])
    with pytest.raises(ValueError):
        run_experiment(demo_data(), **(parameters | options))


@pytest.mark.parametrize("problem", ["single_class", "missing_label", "third_class", "infinite_feature", "rare_label"])
def test_reject_invalid_dataset(problem):
    frame = demo_data()
    if problem == "single_class":
        frame["churn"] = "no"
    elif problem == "missing_label":
        frame.loc[0, "churn"] = None
    elif problem == "third_class":
        frame.loc[0, "churn"] = "other"
    elif problem == "rare_label":
        frame["churn"] = "no"
        frame.loc[0, "churn"] = "yes"
    else:
        frame.loc[0, "activity"] = np.inf
    with pytest.raises(ValueError):
        run_experiment(frame, "churn", "yes", ["Dummy baseline"])


@pytest.mark.parametrize("name", list(MODELS))
def test_preprocessing_handles_missing_and_new_category(name):
    train = pd.DataFrame({"n": [0, 2, np.nan, 4], "cat": ["a", "b", np.nan, "b"]})
    pipeline = make_pipeline(train, name, 42)
    pipeline.fit(train, [0, 0, 1, 1])
    assert pipeline.predict_proba(pd.DataFrame({"n": [np.nan], "cat": ["unseen"]})).shape == (1, 2)
    fitted_imputer = pipeline.named_steps["preprocess"].named_transformers_["numeric"].named_steps["impute"]
    assert fitted_imputer.statistics_[0] == 2


def test_baseline_metrics_on_imbalance():
    metrics = scores([0, 0, 0, 1], np.array([0.25] * 4))
    assert metrics["accuracy"] == 0.75
    assert metrics["recall"] == metrics["f1"] == 0
    assert metrics["roc_auc"] == 0.5


def test_cv_selection_matches_max_f1(report):
    assert report["winner"] == report["comparison"][0]["model"]
    assert report["comparison"][0]["f1"] == max(row["f1"] for row in report["comparison"])
    assert all("holdout" not in row for row in report["comparison"])


def test_holdout_confusion_matrix_counts_all_rows(report):
    assert sum(map(sum, report["holdout"]["confusion_matrix"])) == report["metadata"]["holdout_rows"] == 200


def test_threshold_uses_oof_curve(report):
    selected = next(row for row in report["oof_thresholds"] if row["threshold"] == report["threshold"])
    assert selected["f1"] == max(row["f1"] for row in report["oof_thresholds"])


def test_exports_and_fingerprint(report):
    assert json.loads(export_json(report)) == report
    assert "roc_auc" in export_csv(report)
    assert len(report["metadata"]["fingerprint"]) == 64
    assert "scikit-learn" in report["metadata"]["versions"]


def test_seed_repeats_scores_and_split(report):
    rerun = run_experiment(demo_data(), "churn", "yes", MODELS)
    assert rerun["metadata"] == report["metadata"]
    assert rerun["holdout"] == report["holdout"]


def test_streamlit_runs_baseline():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "apps/modelbench/app.py").run(timeout=20)
    assert not app.exception
    model_selector = next(widget for widget in app.multiselect if widget.label == "Models")
    model_selector.set_value(["Dummy baseline"])
    app.button[0].click().run(timeout=20)
    assert not app.exception
    assert app.session_state.experiments[0]["winner"] == "Dummy baseline"


def test_holdout_is_seen_only_by_winner(monkeypatch):
    from src.modelbench import experiment
    from sklearn.model_selection import train_test_split

    frame = demo_data()
    train, holdout = train_test_split(np.arange(len(frame)), random_state=42,
                                      stratify=frame["churn"], test_size=0.2)
    expected_train, expected_holdout = set(train), set(holdout)
    original = experiment.make_pipeline
    predicted_holdout = []

    class TracedPipeline:
        def __init__(self, pipeline, name):
            self.pipeline = pipeline
            self.name = name

        def fit(self, rows, labels):
            assert set(rows.index) <= expected_train
            self.pipeline.fit(rows, labels)

        def predict_proba(self, rows):
            if set(rows.index) & expected_holdout:
                assert set(rows.index) == expected_holdout
                predicted_holdout.append(self.name)
            return self.pipeline.predict_proba(rows)

    def traced_pipeline(features, name, seed):
        return TracedPipeline(original(features, name, seed), name)

    monkeypatch.setattr(experiment, "make_pipeline", traced_pipeline)
    result = run_experiment(frame, "churn", "yes", ["Dummy baseline", "Logistic regression"], folds=3)
    assert predicted_holdout == [result["winner"]]
