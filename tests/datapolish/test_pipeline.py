from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest

from src.data_cleaning.pipeline import Rules, advise, clean, load_table, outliers, profile


@pytest.mark.parametrize("strategy,expected", [
    ("mean", 4), ("median", 3), ("mode", 3), ("forward", 3), ("constant", 7),
])
def test_imputation(strategy, expected):
    frame = pd.DataFrame({"x": ["3", None, "3", "6"]})
    rules = Rules(conversions={"x": "number"}, missing={"x": strategy}, constants={"x": "7"})
    result, _ = clean(frame, rules)
    assert result["x"].iloc[1] == expected


@pytest.mark.parametrize("method", ["iqr", "zscore"])
def test_outliers(method):
    values = pd.Series([10] * 20 + [100])
    assert outliers(values, method).sum() == 1
    assert not outliers(pd.Series([10, 10]), method).any()


@pytest.mark.parametrize("name,content", [
    ("data.csv", b"a\n1,2"), ("data.csv", b"a,a\n1,2"),
    ("data.txt", b"a\n1"), ("data.csv", b""), ("data.csv", b"x" * 5_000_001),
])
def test_invalid_upload(name, content):
    with pytest.raises(ValueError):
        load_table(name, content)


def test_xlsx_upload():
    content = BytesIO()
    pd.DataFrame({"x": [1, 2]}).to_excel(content, index=False, engine="openpyxl")
    assert load_table("data.xlsx", content.getvalue())["x"].tolist() == ["1", "2"]


def test_csv_preserves_identifiers():
    assert load_table("data.csv", b"id\n001\n")["id"].iloc[0] == "001"


def test_clean_does_not_mutate_original_and_is_idempotent():
    original = pd.DataFrame({"x": ["  A ", "a", None]})
    snapshot = original.copy()
    rules = Rules(normalize=("x",), missing={"x": "mode"}, deduplicate=True)
    first, report = clean(original, rules)
    second, repeated = clean(first, rules)
    pd.testing.assert_frame_equal(original, snapshot)
    pd.testing.assert_frame_equal(first, second)
    assert len(first) == 1
    assert report["changes"] and repeated["changes"] == []


def test_invalid_dates_and_drop_missing():
    frame = pd.DataFrame({"date": ["2025-01-01", "invalid"]})
    result, report = clean(frame, Rules(conversions={"date": "date"}, missing={"date": "drop"}))
    assert len(result) == 1 and report["before"]["invalid_formats"] == 1


def test_reporting_does_not_delete_outliers():
    frame = pd.DataFrame({"x": [0] * 10 + [500]})
    reported, report = clean(frame, Rules(outlier_columns=("x",)))
    assert len(reported) == 11 and report["after"]["potential_outliers"] == 1
    dropped, _ = clean(frame, Rules(outlier_columns=("x",), outlier_action="drop"))
    assert len(dropped) == 10


def test_quality_and_advice():
    frame = pd.DataFrame({"x": [1, 1, None]})
    report = profile(frame)
    assert report["missing"] == report["duplicates"] == 1
    assert report["quality_score"] == 77.8 and len(advise(report)) == 2


def test_fixture_has_one_thousand_rows():
    path = Path("data/datapolish_customers.csv")
    report = profile(load_table(path.name, path.read_bytes()))
    assert report["rows"] == 1000 and report["duplicates"] == 20
