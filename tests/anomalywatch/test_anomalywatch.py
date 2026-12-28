import numpy as np
import pandas as pd
import pytest

from src.anomalywatch.studio import METHODS, demo_data, evaluate_labels, run, split, threshold_from_validation


@pytest.mark.parametrize("scenario", ["Sensors", "Transactions", "Monitoring"])
def test_seeded_scenarios(scenario):
    frame = demo_data(scenario)
    assert frame.equals(demo_data(scenario))
    assert frame["is_anomaly"].sum() == 30


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("with_labels", [False, True])
def test_all_detectors_on_holdout(method, with_labels):
    frame = demo_data()
    report = run(frame, "timestamp", ["temperature", "vibration"], method,
                 label="is_anomaly" if with_labels else None)
    assert report["test_rows"] == 200
    assert report["assignments"]["timestamp"].iloc[0] == frame["timestamp"].iloc[800]
    assert report["assignments"]["anomalywatch_alert"].sum() == report["alerts"]
    assert (report["metrics"] is not None) == with_labels


@pytest.mark.parametrize("values,fraction", [
    ([], .5), ([np.nan], .5), ([np.inf], .5), ([1, 2], 0), ([1, 2], 1), ([[1, 2]], .5),
    ([1, 2], np.nan), ([1, 2], -1), ([1, 2], 2),
])
def test_bad_threshold_inputs(values, fraction):
    with pytest.raises(ValueError):
        threshold_from_validation(values, fraction)


@pytest.mark.parametrize("bad", [
    "missing_timestamp", "invalid_timestamp", "small", "empty_features", "duplicate_features",
    "missing_feature", "timestamp_feature", "label_feature", "bad_label", "infinite",
    "nonnumeric", "missing_training", "duplicate_header",
])
def test_split_validation(bad):
    frame = demo_data()
    args = dict(timestamp="timestamp", features=["temperature"], label="is_anomaly")
    if bad == "missing_timestamp":
        args["timestamp"] = "unknown"
    elif bad == "invalid_timestamp":
        frame["timestamp"] = "bad"
    elif bad == "small":
        frame = frame.iloc[:10]
    elif bad == "empty_features":
        args["features"] = []
    elif bad == "duplicate_features":
        args["features"] = ["temperature", "temperature"]
    elif bad == "missing_feature":
        args["features"] = ["unknown"]
    elif bad == "timestamp_feature":
        args["features"] = ["timestamp"]
    elif bad == "label_feature":
        args["features"] = ["is_anomaly"]
    elif bad == "bad_label":
        frame.loc[0, "is_anomaly"] = 9
    elif bad == "infinite":
        frame.loc[0, "temperature"] = np.inf
    elif bad == "nonnumeric":
        frame["temperature"] = "bad"
    elif bad == "missing_training":
        frame.loc[:600, "temperature"] = np.nan
    else:
        frame.columns = ["timestamp", "temperature", "temperature", "is_anomaly"]
    with pytest.raises(ValueError):
        split(frame, **args)


@pytest.mark.parametrize("method", METHODS)
def test_test_data_cannot_influence_threshold(method):
    frame = demo_data()
    first = run(frame, "timestamp", ["temperature"], method)
    frame.loc[800:, "temperature"] += 100
    second = run(frame, "timestamp", ["temperature"], method)
    assert first["threshold"] == second["threshold"]


def test_score_ranking_undefined_with_one_label():
    result = evaluate_labels([0, 0], [0, 0], [False, False])
    assert result["roc_auc"] is None and result["confusion_matrix"] == [[2, 0], [0, 0]]


def test_streamlit_comparison():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    file = Path(__file__).resolve().parents[2] / "apps/anomalywatch/app.py"
    app = AppTest.from_file(file).run(timeout=20)
    app.button[0].click().run(timeout=20)
    assert not app.exception and len(app.session_state.anomaly_results[1]) == 2
