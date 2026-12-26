"""Customer segmentation with RFM, exact exported assignments, and stability checks."""

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

METHODS = ("NumPy K-Means", "K-Means", "DBSCAN", "Agglomerative", "Gaussian mixture")
FEATURES = ("recency", "frequency", "monetary")
MAX_ROWS = 5000


def synthetic_transactions(seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    for index in range(2500):
        group = index % 4
        count = int(rng.integers(2 + 2*group, 5 + 3*group))
        recent = int(rng.integers(1 + 14*group, 13 + 23*group))
        for visit in range(count):
            purchased_on = date(2025, 1, 1) - timedelta(days=recent + visit * 10)
            amount = round(float(rng.lognormal(3.5 + group * 0.55, 0.32)), 2)
            rows.append((f"C{index+1:04}", purchased_on.isoformat(), amount))
    return pd.DataFrame(rows, columns=["customer_id", "date", "amount"])


def compute_rfm(transactions):
    if not transactions.columns.is_unique or not {"customer_id", "date", "amount"} <= set(transactions):
        raise ValueError("Transaction CSV requires unique headers and customer_id, date, amount.")
    if transactions.empty or len(transactions) > 100_000:
        raise ValueError("Use 1–100,000 transaction rows.")
    identifiers = transactions["customer_id"].astype("string").str.strip()
    dates = pd.to_datetime(transactions["date"], format="ISO8601", errors="coerce", utc=True).dt.normalize()
    amount = pd.to_numeric(transactions["amount"], errors="coerce")
    if identifiers.isna().any() or identifiers.eq("").any() or dates.isna().any():
        raise ValueError("Every transaction needs a customer ID and an ISO date.")
    if not np.isfinite(amount.to_numpy(dtype=float, na_value=np.nan)).all() or (amount < 0).any():
        raise ValueError("Amounts must be finite and nonnegative.")
    table = pd.DataFrame({"customer_id": identifiers, "date": dates, "amount": amount})
    grouped = table.groupby("customer_id", sort=True).agg(
        last=("date", "max"), frequency=("amount", "size"), monetary=("amount", "sum"))
    recency = (dates.max() - grouped.pop("last")).dt.days + 1
    grouped.insert(0, "recency", recency)
    return grouped.reset_index()


def prepare(frame, features):
    if not frame.columns.is_unique or len(set(features)) != len(features) or len(features) < 2:
        raise ValueError("Select at least two distinct features in a dataset with unique headers.")
    if not set(features) <= set(frame) or not 3 <= len(frame) <= MAX_ROWS or len(features) > 30:
        raise ValueError("Use 3–5,000 rows and at most 30 existing features.")
    raw = frame[list(features)]
    numeric = raw.apply(pd.to_numeric, errors="coerce")
    if (raw.notna() & numeric.isna()).any().any():
        raise ValueError("Clustering features must be numeric.")
    data = numeric.to_numpy(dtype=float, na_value=np.nan)
    if np.isinf(data).any() or np.isnan(data).all(axis=0).any():
        raise ValueError("Features cannot contain infinity or be entirely missing.")
    imputed = SimpleImputer(strategy="median").fit_transform(data)
    if not np.any(np.ptp(imputed, axis=0) > 0):
        raise ValueError("At least one feature must vary.")
    return StandardScaler().fit_transform(imputed)


@dataclass
class NumpyResult:
    labels: np.ndarray
    centers: np.ndarray
    inertia: float
    iterations: int


def numpy_kmeans(values, k, *, seed=42, max_iter=150, tolerance=1e-5):
    values = np.asarray(values, dtype=float)
    if (values.ndim != 2 or not values.shape[1] or not np.isfinite(values).all()
            or type(k) is not int or not 2 <= k <= len(values)
            or type(max_iter) is not int or max_iter < 1
            or not np.isfinite(tolerance) or tolerance < 0):
        raise ValueError("Use finite 2D data, a valid k, positive iterations, and a finite nonnegative tolerance.")
    rng = np.random.default_rng(seed)
    centers = values[rng.choice(len(values), k, replace=False)].copy()

    def assign(current):
        distances = ((values[:, None, :] - current) ** 2).sum(axis=2)
        labels = distances.argmin(axis=1)
        return labels, distances[np.arange(len(values)), labels]

    for iteration in range(1, max_iter + 1):
        labels, errors = assign(centers)
        updated = centers.copy()
        farthest = iter(np.argsort(-errors, kind="stable"))
        for label in range(k):
            members = values[labels == label]
            updated[label] = members.mean(axis=0) if len(members) else values[next(farthest)]
        movement = np.linalg.norm(updated-centers, axis=1).max()
        centers = updated
        if movement <= tolerance:
            break
    labels, errors = assign(centers)
    return NumpyResult(labels, centers, float(errors.sum()), iteration)


def fit_labels(values, method, *, k=4, eps=0.5, min_samples=5, seed=42):
    if method not in METHODS:
        raise ValueError("Choose a supported clustering method.")
    if method != "DBSCAN" and (type(k) is not int or not 2 <= k < len(values)):
        raise ValueError("Use k between two and the number of rows minus one.")
    if method == "DBSCAN" and (not np.isfinite(eps) or eps <= 0
                                or type(min_samples) is not int or min_samples < 2):
        raise ValueError("DBSCAN needs positive finite epsilon and at least two minimum samples.")
    if method == "NumPy K-Means":
        result = numpy_kmeans(values, k, seed=seed)
        return result.labels, {"inertia": result.inertia, "iterations": result.iterations}
    if method == "Gaussian mixture":
        model = GaussianMixture(n_components=k, random_state=seed, reg_covar=1e-5).fit(values)
        return model.predict(values), {"bic": float(model.bic(values)),
                                        "aic": float(model.aic(values)),
                                        "converged": bool(model.converged_)}
    model = {"K-Means": lambda: KMeans(n_clusters=k, random_state=seed, n_init=10),
             "DBSCAN": lambda: DBSCAN(eps=eps, min_samples=min_samples),
             "Agglomerative": lambda: AgglomerativeClustering(n_clusters=k)}[method]()
    labels = model.fit_predict(values)
    extra = {"inertia": float(model.inertia_)} if method == "K-Means" else {}
    return labels, extra


def quality(values, labels, seed=42):
    labels = np.asarray(labels)
    keep = labels != -1
    groups = len(np.unique(labels[keep]))
    kept = int(keep.sum())
    report = dict(clusters=groups, noise=int((~keep).sum()), scored_rows=kept,
                  silhouette=None, davies_bouldin=None, calinski_harabasz=None)
    if 2 <= groups < kept:
        features, included = values[keep], labels[keep]
        report.update(silhouette=float(silhouette_score(features, included, random_state=seed)),
                      davies_bouldin=float(davies_bouldin_score(features, included)),
                      calinski_harabasz=float(calinski_harabasz_score(features, included)))
    return report


def profile(frame, features, labels):
    values = frame[list(features)].apply(pd.to_numeric, errors="coerce").copy()
    grouping = values.groupby(np.asarray(labels))
    means = grouping.mean().add_suffix("_mean")
    medians = grouping.median().add_suffix("_median")
    result = grouping.size().rename("rows").to_frame().join(means).join(medians)
    return result.rename_axis("cluster").reset_index()


def analyze(frame, features, method, *, k=4, eps=0.5, min_samples=5, seed=42):
    values = prepare(frame, features)
    options = dict(k=k, eps=eps, min_samples=min_samples, seed=seed)
    with threadpool_limits(limits=1):
        labels, extra = fit_labels(values, method, **options)
        sampled = np.sort(np.random.default_rng(seed).choice(len(values), max(3, int(len(values)*.8)), replace=False))
        stability = None
        if (method == "DBSCAN" or k < len(sampled)) and len(np.unique(labels[sampled])) >= 2:
            repeated, _ = fit_labels(prepare(frame.iloc[sampled], features), method, **options)
            stability = float(adjusted_rand_score(labels[sampled], repeated))
        projection = PCA(n_components=2, random_state=seed).fit_transform(values)
        metrics = quality(values, labels, seed)
    assignments = frame.copy()
    if {"clusterscope_cluster", "clusterscope_pc1", "clusterscope_pc2"} & set(assignments):
        raise ValueError("Rename columns reserved for exported cluster assignments.")
    assignments["clusterscope_cluster"] = labels
    assignments["clusterscope_pc1"], assignments["clusterscope_pc2"] = projection.T
    return {"method": method, "metrics": metrics, "diagnostics": extra, "stability_ari": stability,
            "profiles": profile(frame, features, labels), "assignments": assignments}
