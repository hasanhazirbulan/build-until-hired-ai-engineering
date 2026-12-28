import json

import numpy as np
import pytest

from src.explainml.studio import MODELS, demo_data, dependence, explain_row, importance, model_card, train, what_if


@pytest.fixture(scope="module", params=list(MODELS))
def result(request):
    name = request.param
    task, _ = MODELS[name]
    frame, target, positive = demo_data(task)
    return train(frame.iloc[:220], target, name, positive)


def test_all_models_have_held_out_metrics(result):
    assert len(result.holdout) == 44
    assert all(np.isfinite(value) for value in result.metrics.values())
    assert set(result.train.index).isdisjoint(result.holdout.index)


def test_permutation_importance_is_per_original_feature(result):
    rows = importance(result)
    assert set(rows["feature"]) == set(result.train.columns)
    assert np.isfinite(rows["mean_drop"]).all()


def test_pdp_is_mean_of_ice(result):
    column = result.train.select_dtypes(include="number").columns[0]
    response = dependence(result, column, steps=5, sample_size=4)
    assert response["PDP"].to_numpy() == pytest.approx(response.filter(like="ICE").mean(axis=1))


def test_no_change_returns_same_prediction(result):
    assert what_if(result, 0, {})["delta"] == 0


def test_model_card_exports_valid_json(result):
    card = json.loads(json.dumps(model_card(result), allow_nan=False))
    assert card["model"] == result.name and card["holdout_rows"] == 44


def test_shap_is_additive_on_prediction_scale(result):
    row = explain_row(result, 0)
    assert row["base"] + sum(row["contributions"].values()) == pytest.approx(row["prediction"])


@pytest.mark.parametrize("case", ["bad_model", "missing_target", "small", "null_target", "multiclass",
                                  "bad_positive", "no_features", "infinite", "rare", "duplicate_header"])
def test_invalid_training_inputs(case):
    data, target, positive = demo_data("classification")
    name = "Logistic regression"
    if case == "bad_model":
        name = "invalid"
    elif case == "missing_target":
        target = "unknown"
    elif case == "small":
        data = data.iloc[:20]
    elif case == "null_target":
        data.loc[0, target] = None
    elif case == "multiclass":
        data.loc[0, target] = "other"
    elif case == "bad_positive":
        positive = "invalid"
    elif case == "no_features":
        data = data[[target]]
    elif case == "infinite":
        data.loc[0, "activity"] = np.inf
    elif case == "rare":
        data[target] = "no"
        data.loc[0, target] = "yes"
    else:
        data.columns = ["same", "same", *data.columns[2:]]
    with pytest.raises(ValueError):
        train(data, target, name, positive)


@pytest.fixture(scope="module")
def classifier():
    data, target, positive = demo_data("classification")
    return train(data.iloc[:200], target, "Logistic regression", positive)


@pytest.mark.parametrize("index,changes", [
    (-1, {}), (1000, {}), (0, {"unknown": 1}), (0, {"activity": 10000}), (0, {"channel": "unknown"}),
])
def test_what_if_rejects_invalid_scenarios(classifier, index, changes):
    with pytest.raises(ValueError):
        what_if(classifier, index, changes)


def test_streamlit_training():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    file = Path(__file__).resolve().parents[2] / "apps/explainml/app.py"
    app = AppTest.from_file(file).run(timeout=20)
    app.button[0].click().run(timeout=25)
    assert not app.exception and app.session_state.explain_study.task == "classification"
