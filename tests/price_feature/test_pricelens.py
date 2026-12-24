import numpy as np
import pytest

from src.pricelens.studio import MODELS, demo_data, interval_radius, run


@pytest.mark.parametrize("residuals,coverage,expected", [
    ([1, 2, 3, 4], .5, 3), ([4, 1, 2, 3], .8, 4),
    ([0, 0, 0, 0], .5, 0), ([1, 1, 4, 9], .5, 4),
    ([1, 2, 3, 4, 5, 6, 7, 8, 9], .9, 9),
    ([1, 2, 3, 4], .2, 1), ([.1, .2, .3, .4], .4, .2),
])
def test_finite_sample_order_statistic(residuals, coverage, expected):
    assert interval_radius(residuals, coverage) == expected


@pytest.mark.parametrize("residuals,coverage", [
    ([], .9), ([1], .9), ([1, 2], 0), ([1, 2], 1), ([-1, 2], .5),
    ([1, np.inf], .5), ([1, np.nan], .5), ([[1, 2]], .5), ([1, 2], np.nan),
])
def test_invalid_calibration_inputs(residuals, coverage):
    with pytest.raises(ValueError):
        interval_radius(residuals, coverage)


@pytest.mark.parametrize("name", list(MODELS))
def test_regressors_complete_independent_evaluation(name):
    report = run(demo_data(), "price", [name])
    assert report["winner"] == name
    assert report["split"] == dict(train=360, calibration=120, holdout=120)
    assert np.isfinite(report["holdout"]["rmse"])


@pytest.mark.parametrize("problem", [
    "small", "missing_target", "no_features", "constant", "null",
    "infinite", "infinite_predictor", "unknown_model", "no_models", "nonnumeric",
])
def test_invalid_data(problem):
    frame = demo_data()
    target, models = "price", ["Median baseline"]
    if problem == "small":
        frame = frame.iloc[:20]
    elif problem == "missing_target":
        target = "absent"
    elif problem == "no_features":
        frame = frame[["price"]]
    elif problem == "constant":
        frame["price"] = 0
    elif problem == "null":
        frame.loc[0, "price"] = np.nan
    elif problem == "infinite":
        frame.loc[0, "price"] = np.inf
    elif problem == "infinite_predictor":
        frame.loc[0, "area"] = np.inf
    elif problem == "unknown_model":
        models = ["invalid"]
    elif problem == "no_models":
        models = []
    else:
        frame["price"] = "unknown"
    with pytest.raises(ValueError):
        run(frame, target, models)


def test_winner_uses_lowest_training_cv_error():
    report = run(demo_data(), "price", ["Ridge", "Median baseline"])
    assert report["winner"] == min(report["comparison"], key=lambda row: row["cv_mae"])["model"]


def test_intervals_and_coverage_agree():
    report = run(demo_data(), "price", ["Ridge"])
    rows = report["holdout"]["rows"]
    assert all(row["lower"] <= row["predicted"] <= row["upper"] for row in rows)
    assert sum(row["covered"] for row in rows) / len(rows) == report["holdout"]["coverage"]


def test_reproducible_demo():
    assert demo_data().equals(demo_data())


def test_streamlit_baseline():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "apps/pricelens/app.py").run()
    app.multiselect[0].set_value(["Median baseline"])
    app.button[0].click().run(timeout=20)
    assert not app.exception and app.metric[0].label == "Holdout MAE"


def test_single_and_batch_predictions():
    from src.pricelens.studio import fit_experiment, predict

    frame = demo_data()
    report, fitted = fit_experiment(frame, "price", ["Ridge"])
    radius = report["holdout"]["radius"]
    batch = predict(fitted, frame.iloc[:3].drop(columns="price"), radius)
    same_row = predict(fitted, frame.iloc[[0]].drop(columns="price"), radius)
    assert batch["prediction"].iloc[0] == pytest.approx(same_row["prediction"].iloc[0])
    assert (batch["upper"] - batch["lower"]).to_numpy() == pytest.approx([2 * radius] * 3)
    missing_category = frame.iloc[[0]].drop(columns="price").assign(district=np.nan)
    assert np.isfinite(predict(fitted, missing_category, radius)["prediction"].iloc[0])
    with pytest.raises(ValueError, match="trained feature columns"):
        predict(fitted, frame[["area"]], radius)
