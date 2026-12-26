import numpy as np
import pandas as pd
import pytest

from src.clusterscope.studio import (
    FEATURES, METHODS, analyze, compute_rfm, fit_labels, numpy_kmeans, prepare, profile,
    quality, synthetic_transactions,
)


@pytest.fixture
def transactions():
    return pd.DataFrame(dict(customer_id=["B", "A", "A"],
                             date=["2025-01-05", "2025-01-01", "2025-01-03"],
                             amount=[9, 2, 3]))


@pytest.fixture
def points():
    rng = np.random.default_rng(4)
    return np.vstack([rng.normal(-3, .1, (20, 2)), rng.normal(3, .1, (20, 2))])


@pytest.mark.parametrize("problem", [
    "empty", "missing_id", "blank_id", "invalid_date", "negative", "invalid_amount", "infinite",
    "missing_column", "duplicate_header",
])
def test_rfm_rejects_invalid_transactions(transactions, problem):
    if problem == "empty":
        transactions = transactions.iloc[:0]
    elif problem == "missing_column":
        transactions = transactions.drop(columns="date")
    elif problem == "duplicate_header":
        transactions.columns = ["customer_id", "date", "date"]
    elif problem in {"missing_id", "blank_id"}:
        transactions.loc[0, "customer_id"] = None if problem == "missing_id" else " "
    elif problem == "invalid_date":
        transactions.loc[0, "date"] = "bad"
    else:
        transactions["amount"] = transactions["amount"].astype(object)
        transactions.loc[0, "amount"] = {"negative": -1, "invalid_amount": "??",
                                         "infinite": np.inf}[problem]
    with pytest.raises(ValueError):
        compute_rfm(transactions)


def test_rfm_anchor_and_totals(transactions):
    assert compute_rfm(transactions).to_dict("records") == [
        dict(customer_id="A", recency=3, frequency=2, monetary=5),
        dict(customer_id="B", recency=1, frequency=1, monetary=9),
    ]


def test_repeatable_demo_has_2500_customers():
    rows = synthetic_transactions()
    assert rows.equals(synthetic_transactions())
    assert len(compute_rfm(rows)) == 2500


@pytest.mark.parametrize("problem", [
    "missing", "duplicate", "only_one", "few_rows", "many_rows", "nonnumeric",
    "empty_feature", "infinite", "constant",
])
def test_prepare_rejects_bad_feature_tables(problem):
    frame = pd.DataFrame(dict(a=[0, 1, 2], b=[1, 3, 9]))
    features = ["a", "b"]
    if problem == "missing":
        features = ["a", "absent"]
    elif problem == "duplicate":
        features = ["a", "a"]
    elif problem == "only_one":
        features = ["a"]
    elif problem == "few_rows":
        frame = frame.iloc[:2]
    elif problem == "many_rows":
        frame = pd.concat([frame] * 1700)
    elif problem == "nonnumeric":
        frame["a"] = ["a", "b", "c"]
    elif problem == "empty_feature":
        frame["a"] = np.nan
    elif problem == "infinite":
        frame["a"] = np.inf
    else:
        frame.loc[:, :] = 1
    with pytest.raises(ValueError):
        prepare(frame, features)


def test_prepare_imputes_and_scales():
    result = prepare(pd.DataFrame(dict(a=[1, np.nan, 3], b=[3, 2, 1])), ("a", "b"))
    assert result[1, 0] == pytest.approx(0)
    assert result.mean(axis=0) == pytest.approx([0, 0])
    assert result.std(axis=0) == pytest.approx([1, 1])


@pytest.mark.parametrize("k,iterations,tolerance", [
    (1, 10, 0), (100, 10, 0), (True, 10, 0), (2, 0, 0), (2, 10, -1),
    (2, 10, np.nan),
])
def test_numpy_rejects_invalid_controls(points, k, iterations, tolerance):
    with pytest.raises(ValueError):
        numpy_kmeans(points, k, max_iter=iterations, tolerance=tolerance)


def test_numpy_reproducibility_convergence_and_inertia(points):
    first, second = (numpy_kmeans(points, 2) for _ in range(2))
    assert np.array_equal(first.labels, second.labels)
    assert first.iterations < 150
    assert first.inertia == pytest.approx(np.sum((points-first.centers[first.labels])**2))


def test_numpy_handles_empty_clusters():
    result = numpy_kmeans(np.ones((5, 2)), 4)
    assert result.inertia == 0 and np.isfinite(result.centers).all()


@pytest.mark.parametrize("method", METHODS)
def test_algorithms_return_assignments(points, method):
    labels, details = fit_labels(points, method, k=2, eps=.5, min_samples=3)
    assert sorted(set(labels)) == [0, 1]
    if method == "Gaussian mixture":
        assert np.isfinite(details["bic"]) and np.isfinite(details["aic"])


@pytest.mark.parametrize("method,options", [
    ("unknown", {}), ("K-Means", {"k": 40}), ("DBSCAN", {"eps": 0}),
    ("DBSCAN", {"min_samples": 1}), ("DBSCAN", {"eps": np.inf}),
])
def test_algorithm_input_validation(points, method, options):
    with pytest.raises(ValueError):
        fit_labels(points, method, **options)


def test_dbscan_all_noise_has_undefined_scores(points):
    labels, _ = fit_labels(points, "DBSCAN", eps=.000001, min_samples=3)
    metrics = quality(points, labels)
    assert metrics["clusters"] == 0 and metrics["noise"] == 40
    assert metrics["silhouette"] is metrics["davies_bouldin"] is None


def test_quality_is_invariant_to_cluster_label_permutation(points):
    labels = np.repeat([0, 1], 20)
    assert quality(points, labels) == quality(points, 1-labels)


def test_projection_profiles_stability_and_csv(points):
    frame = pd.DataFrame(points, columns=["a", "b"])
    result = analyze(frame, ("a", "b"), "K-Means", k=2)
    assert result["stability_ari"] == 1
    assert result["profiles"]["rows"].sum() == len(frame)
    assert np.isfinite(result["assignments"][["clusterscope_pc1", "clusterscope_pc2"]]).all().all()
    assert "clusterscope_cluster" in result["assignments"].to_csv(index=False)
    pd.testing.assert_frame_equal(frame, pd.DataFrame(points, columns=["a", "b"]))


def test_profile_keeps_noise_separate():
    report = profile(pd.DataFrame(dict(a=[1, 3, 9])), ("a",), [0, 0, -1])
    assert report.set_index("cluster").loc[-1, "a_mean"] == 9
    assert report.set_index("cluster").loc[0, "a_median"] == 2


def test_streamlit_demo():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    file = Path(__file__).resolve().parents[2] / "apps/clusterscope/app.py"
    app = AppTest.from_file(file).run(timeout=20)
    next(item for item in app.multiselect if item.label == "Algorithms").set_value(["K-Means"])
    app.button[0].click().run(timeout=25)
    assert not app.exception and app.session_state.results[0]["metrics"]["scored_rows"] == 2500
