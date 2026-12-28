"""Anomaly scoring and threshold calibration for chronological data."""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.metrics import average_precision_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

METHODS = ("Z-score", "IQR", "MAD", "Isolation Forest", "Local Outlier Factor", "One-Class SVM")


def demo_data(scenario="Sensors"):
    settings = {"Sensors": ("temperature", "vibration"), "Transactions": ("amount", "velocity"),
                "Monitoring": ("latency", "cpu_load")}
    if scenario not in settings:
        raise ValueError("Unknown demo scenario.")
    rng = np.random.default_rng(42)
    data = rng.normal(size=(1000, 2))
    labels = np.zeros(len(data), dtype=int)
    anomalies = rng.choice(np.arange(600, len(data)), size=30, replace=False)
    labels[anomalies] = 1
    data[anomalies] += rng.uniform(3, 6, (len(anomalies), 2))
    return pd.DataFrame({"timestamp": pd.date_range("2025-01-01", periods=len(data), freq="h"),
                         settings[scenario][0]: data[:, 0], settings[scenario][1]: data[:, 1],
                         "is_anomaly": labels})


def split(frame, timestamp, features, label=None):
    if (not frame.columns.is_unique or timestamp not in frame or len(frame) < 50 or len(frame) > 10000
            or not features or len(set(features)) != len(features) or not set(features) <= set(frame)
            or timestamp in features or label in features or label == timestamp):
        raise ValueError("Use 50–10,000 rows and distinct feature, timestamp, and optional label columns.")
    times = pd.to_datetime(frame[timestamp], format="ISO8601", utc=True, errors="coerce")
    if times.isna().any():
        raise ValueError("Every timestamp must be a valid ISO date or datetime.")
    order = times.argsort(kind="stable").to_numpy()
    table = frame.iloc[order].copy()
    raw = table[list(features)]
    numeric = raw.apply(pd.to_numeric, errors="coerce")
    values = numeric.to_numpy(dtype=float, na_value=np.nan)
    if (raw.notna() & numeric.isna()).any().any() or np.isinf(values).any():
        raise ValueError("Selected features must contain finite numbers or missing cells.")
    train_end, validation_end = int(len(table)*.6), int(len(table)*.8)
    if np.isnan(values[:train_end]).all(axis=0).any():
        raise ValueError("Every feature needs at least one observed training value.")
    if label is not None:
        if label not in table or not table[label].isin([0, 1]).all():
            raise ValueError("Optional ground-truth labels must be 0 or 1.")
    return table, values, train_end, validation_end


def score_detector(train, values, method):
    if method in {"Z-score", "IQR", "MAD"}:
        if method == "Z-score":
            center, spread = train.mean(axis=0), train.std(axis=0)
            distances = np.abs(values - center)
        elif method == "IQR":
            lower, upper = np.quantile(train, [.25, .75], axis=0)
            spread = upper-lower
            distances = np.maximum(0, np.maximum(lower-values, values-upper))
        else:
            center = np.median(train, axis=0)
            spread = np.median(np.abs(train-center), axis=0) * 1.4826
            distances = np.abs(values-center)
        return (distances / np.where(spread > 0, spread, 1)).max(axis=1)
    factory = {
        "Isolation Forest": lambda: IsolationForest(n_estimators=80, random_state=42, n_jobs=1),
        "Local Outlier Factor": lambda: LocalOutlierFactor(n_neighbors=min(20, len(train)-1), novelty=True),
        "One-Class SVM": lambda: OneClassSVM(nu=.05, gamma="scale"),
    }
    if method not in factory:
        raise ValueError("Choose a supported detector.")
    return -factory[method]().fit(train).score_samples(values)


def threshold_from_validation(validation_scores, alert_fraction):
    data = np.asarray(validation_scores, dtype=float)
    if data.ndim != 1 or data.size == 0 or not np.isfinite(data).all() or not 0 < alert_fraction < 1:
        raise ValueError("Use finite validation scores and an alert fraction in (0, 1).")
    return float(np.quantile(data, 1-alert_fraction, method="higher"))


def evaluate_labels(labels, scores, alerts):
    metrics = dict(precision=float(precision_score(labels, alerts, zero_division=0)),
                   recall=float(recall_score(labels, alerts, zero_division=0)),
                   f1=float(f1_score(labels, alerts, zero_division=0)),
                   confusion_matrix=confusion_matrix(labels, alerts, labels=[0, 1]).tolist(),
                   roc_auc=None, average_precision=None)
    if len(np.unique(labels)) == 2:
        metrics.update(roc_auc=float(roc_auc_score(labels, scores)),
                       average_precision=float(average_precision_score(labels, scores)))
    return metrics


def run(frame, timestamp, features, method, *, alert_fraction=.05, label=None):
    table, values, train_end, validation_end = split(frame, timestamp, features, label)
    reserved = {"anomalywatch_score", "anomalywatch_alert"}
    if reserved & set(frame):
        raise ValueError("Rename columns reserved for anomaly scoring output.")
    imputer = SimpleImputer(strategy="median").fit(values[:train_end])
    training = imputer.transform(values[:train_end])
    scaler = StandardScaler().fit(training)
    reference = scaler.transform(training)
    scored = score_detector(reference, scaler.transform(imputer.transform(values[train_end:])), method)
    validation_size = validation_end - train_end
    cutoff = threshold_from_validation(scored[:validation_size], alert_fraction)
    holdout_scores = scored[validation_size:]
    alerts = holdout_scores > cutoff
    assignments = table.iloc[validation_end:].copy()
    assignments["anomalywatch_score"] = holdout_scores
    assignments["anomalywatch_alert"] = alerts
    return dict(method=method, threshold=cutoff, train_rows=train_end, validation_rows=validation_size,
                test_rows=len(alerts), alerts=int(alerts.sum()), assignments=assignments,
                metrics=evaluate_labels(assignments[label], holdout_scores, alerts) if label else None)
