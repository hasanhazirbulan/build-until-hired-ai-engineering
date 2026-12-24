import numpy as np
import pandas as pd
import pytest

from src.featureforge.studio import CorrelationFilter, FeatureEngineering, SELECTORS, demo_data, run, selection


@pytest.mark.parametrize("column,expected", [
    ("amount__log", np.log1p(8)), ("amount__missing", 0),
    ("count__log", np.log1p(2)), ("count__missing", 0),
    ("amount__per__count", 4), ("amount__x__count", 16),
    ("joined__year", 2024), ("joined__month", 1), ("joined__weekday", 0),
])
def test_recipe_outputs(column, expected):
    frame = pd.DataFrame(dict(amount=[8], count=[2], joined=["2024-01-01"]))
    transformed = FeatureEngineering(("amount", "count"), ("joined",)).fit_transform(frame)
    assert transformed[column].iloc[0] == pytest.approx(expected)
    assert list(frame) == ["amount", "count", "joined"]


@pytest.mark.parametrize("value", [0, np.nan, -0.0])
def test_ratio_missing_for_invalid_denominator(value):
    frame = pd.DataFrame(dict(a=[10], b=[value]))
    assert pd.isna(FeatureEngineering(("a", "b")).fit_transform(frame)["a__per__b"].iloc[0])


@pytest.mark.parametrize("method", SELECTORS)
def test_all_selectors_work_end_to_end(method):
    result = run(demo_data(), "converted", "yes", numeric=("spend", "visits"),
                 dates=("joined",), method=method)
    assert len(result["comparison"]) == 3
    assert result["holdout"]["rows"] == 120
    assert result["final_features"]


@pytest.mark.parametrize("row,limit", [
    ([1, 2, 1], .95), ([-1, 1, -1], .95), ([3, 0, 3], .5),
])
def test_correlation_removes_duplicates(row, limit):
    a = np.asarray(row, dtype=float)
    values = np.column_stack([a, a, -a, np.ones(len(a))])
    selector = CorrelationFilter(limit).fit(values)
    assert selector.get_support().tolist() == [True, False, False, False]
    assert selector.transform(values).shape == (3, 1)


@pytest.mark.parametrize("problem", [
    "absent", "single_class", "missing_label", "bad_positive", "rare_class",
    "bad_date_column", "bad_numeric_column", "bad_selector", "duplicate_header",
])
def test_invalid_experiment(problem):
    frame = demo_data()
    params = dict(target="converted", positive="yes")
    if problem == "absent":
        params["target"] = "missing"
    elif problem == "single_class":
        frame["converted"] = "yes"
    elif problem == "missing_label":
        frame.loc[0, "converted"] = None
    elif problem == "bad_positive":
        params["positive"] = "absent"
    elif problem == "rare_class":
        frame["converted"] = "no"
        frame.loc[0, "converted"] = "yes"
    elif problem == "bad_date_column":
        params["dates"] = ["unknown"]
    elif problem == "bad_numeric_column":
        params["numeric"] = ["unknown"]
    elif problem == "bad_selector":
        params["method"] = "unknown"
    else:
        frame.columns = ["dup", "dup", *frame.columns[2:]]
    with pytest.raises(ValueError):
        run(frame, **params)


@pytest.mark.parametrize("value", ["bogus", "", None])
def test_invalid_dates_remain_missing(value):
    transformed = FeatureEngineering(dates=("date",)).fit_transform(pd.DataFrame({"date": [value]}))
    assert pd.isna(transformed["date__month"].iloc[0])


def test_existing_derived_name_is_rejected():
    with pytest.raises(ValueError, match="collides"):
        FeatureEngineering(("a",)).fit_transform(pd.DataFrame({"a": [1], "a__log": [2]}))


def test_invalid_selector_factory():
    with pytest.raises(ValueError):
        selection("unsupported", 42, 5)


def test_training_winner_and_holdout():
    result = run(demo_data(), "converted", "yes", numeric=("spend", "visits"))
    assert result["winner"] == max(result["comparison"], key=lambda row: row["cv_f1"])["experiment"]
    assert 0 <= result["holdout"]["roc_auc"] <= 1


def test_constant_columns_are_rejected_by_correlation_filter():
    with pytest.raises(ValueError):
        CorrelationFilter().fit(np.ones((4, 2)))


def test_streamlit_demo():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "apps/featureforge/app.py").run()
    app.button[0].click().run(timeout=20)
    assert not app.exception and "holdout F1" in app.metric[0].label
