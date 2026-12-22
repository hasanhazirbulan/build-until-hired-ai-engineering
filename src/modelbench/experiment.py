"""Reproducible binary classification with isolated holdout evaluation."""

from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
import csv
import json
import time

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.datasets import make_classification
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score, precision_score, recall_score,
    roc_auc_score, roc_curve,
)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

MAX_BYTES = 5_000_000
MODELS = {
    "Dummy baseline": lambda seed: DummyClassifier(strategy="prior"),
    "Logistic regression": lambda seed: LogisticRegression(max_iter=1000, random_state=seed),
    "Decision tree": lambda seed: DecisionTreeClassifier(max_depth=6, random_state=seed),
    "Random forest": lambda seed: RandomForestClassifier(
        n_estimators=80, max_depth=8, random_state=seed, n_jobs=1),
}


def demo_data():
    values, target = make_classification(
        n_samples=1000, n_features=5, n_informative=3, n_redundant=1,
        weights=[0.7, 0.3], random_state=42,
    )
    frame = pd.DataFrame(values, columns=["activity", "tenure", "spend", "support", "visits"])
    frame["channel"] = np.where(frame["activity"] > 0, "web", "mobile")
    frame.loc[::17, "spend"] = np.nan
    frame.loc[::29, "channel"] = np.nan
    frame["churn"] = np.where(target == 1, "yes", "no")
    return frame


def read_csv(payload):
    if not 0 < len(payload) <= MAX_BYTES:
        raise ValueError("Choose a nonempty CSV up to 5 MB.")
    reader = csv.reader(payload.decode("utf-8-sig").splitlines(keepends=True), strict=True)
    try:
        header = next(reader, [])
        if not header or any(not name.strip() for name in header) or len(header) != len(set(header)):
            raise ValueError("CSV headers must be nonempty and unique.")
        for row in reader:
            if row and len(row) != len(header):
                raise ValueError(f"CSV record ending at line {reader.line_num} has the wrong width.")
    except csv.Error as error:
        raise ValueError(f"Malformed CSV: {error}") from error
    return pd.read_csv(BytesIO(payload), encoding="utf-8-sig")


def make_pipeline(features, name, seed):
    numeric = features.select_dtypes(include="number").columns.tolist()
    categorical = [column for column in features if column not in numeric]
    preprocessing = ColumnTransformer([
        ("numeric", Pipeline([
            ("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
            ("scale", StandardScaler()),
        ]), numeric),
        ("categorical", Pipeline([
            ("impute", SimpleImputer(strategy="constant", fill_value="__missing__")),
            ("encode", OneHotEncoder(handle_unknown="ignore")),
        ]), categorical),
    ])
    return Pipeline([("preprocess", preprocessing), ("classifier", MODELS[name](seed))])


def scores(y, probabilities, threshold=0.5):
    predicted = (probabilities >= threshold).astype(int)
    return dict(accuracy=float(accuracy_score(y, predicted)),
                precision=float(precision_score(y, predicted, zero_division=0)),
                recall=float(recall_score(y, predicted, zero_division=0)),
                f1=float(f1_score(y, predicted, zero_division=0)),
                roc_auc=float(roc_auc_score(y, probabilities)))


def run_experiment(frame, target, positive, models, *, excluded=(), test_size=0.2, folds=5, seed=42):
    if not frame.columns.is_unique or target not in frame:
        raise ValueError("Select a target in a dataset with unique headers.")
    if frame[target].isna().any():
        raise ValueError("Target labels cannot be missing.")
    labels = frame[target].astype(str)
    classes = sorted(labels.unique())
    if len(classes) != 2 or positive not in classes:
        raise ValueError("Select a positive label for a binary target.")
    models = tuple(dict.fromkeys(models))
    if not models or any(name not in MODELS for name in models):
        raise ValueError("Select at least one supported model.")
    if not 0.1 <= test_size <= 0.4 or type(folds) is not int or not 2 <= folds <= 10:
        raise ValueError("Use a holdout fraction from 0.1 to 0.4 and 2–10 folds.")
    features = frame.drop(columns=[target, *sorted(set(excluded) - {target})], errors="ignore").copy()
    if features.empty:
        raise ValueError("Keep at least one feature and one row.")
    numeric = features.select_dtypes(include="number").columns
    if np.isinf(features[numeric].to_numpy(dtype=float, na_value=np.nan)).any():
        raise ValueError("Numeric features cannot contain infinity.")
    for column in features.columns.difference(numeric):
        features[column] = features[column].map(lambda value: np.nan if pd.isna(value) else str(value))
    y = (labels == positive).astype(int).to_numpy()
    if np.bincount(y).min() < 2:
        raise ValueError("Each class needs at least two rows.")
    train, holdout = train_test_split(np.arange(len(y)), test_size=test_size, stratify=y, random_state=seed)
    x_train, y_train = features.iloc[train], y[train]
    if np.bincount(y_train, minlength=2).min() < folds or len(set(y[holdout])) != 2:
        raise ValueError("Both classes must appear in the holdout and every training fold. Collect more data or reduce folds.")
    splitter = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)
    splits = list(splitter.split(x_train, y_train))
    comparisons, predictions = [], {}
    for name in models:
        start = time.perf_counter()
        oof = np.empty(len(train))
        fold_scores = []
        for fit, validation in splits:
            pipeline = make_pipeline(x_train, name, seed)
            pipeline.fit(x_train.iloc[fit], y_train[fit])
            probability = pipeline.predict_proba(x_train.iloc[validation])[:, 1]
            oof[validation] = probability
            fold_scores.append(scores(y_train[validation], probability))
        averages = {key: float(np.mean([result[key] for result in fold_scores]))
                    for key in fold_scores[0]}
        comparisons.append(dict(model=name, **averages,
                                f1_std=float(np.std([result["f1"] for result in fold_scores])),
                                duration_seconds=time.perf_counter() - start))
        predictions[name] = oof
    comparisons.sort(key=lambda row: (-row["f1"], row["model"]))
    selected = comparisons[0]["model"]
    oof = predictions[selected]
    threshold_curve = [dict(threshold=float(value), **scores(y_train, oof, value))
                       for value in (step / 100 for step in range(5, 100, 5))]
    chosen = max(threshold_curve, key=lambda row: (row["f1"], -abs(row["threshold"] - 0.5)))
    threshold = chosen["threshold"]
    model = make_pipeline(x_train, selected, seed)
    model.fit(x_train, y_train)
    probability = model.predict_proba(features.iloc[holdout])[:, 1]
    false_positive, true_positive, _ = roc_curve(y[holdout], probability)
    holdout_report = dict(**scores(y[holdout], probability, threshold),
                          confusion_matrix=confusion_matrix(y[holdout], probability >= threshold, labels=[0, 1]).tolist(),
                          roc=[dict(fpr=float(fp), tpr=float(tp)) for fp, tp in zip(false_positive, true_positive)])
    fingerprint = sha256(frame.to_csv(index=False).encode()).hexdigest()
    return dict(metadata=dict(seed=seed, folds=folds, test_size=test_size, target=target,
                              positive=positive, negative=next(label for label in classes if label != positive),
                              features=features.columns.tolist(), rows=len(frame), training_rows=len(train),
                              holdout_rows=len(holdout), fingerprint=fingerprint,
                              versions={package: version(package) for package in ("scikit-learn", "numpy", "pandas")}),
                comparison=comparisons, winner=selected, threshold=threshold,
                oof_thresholds=threshold_curve, holdout=holdout_report)


def export_json(report):
    return json.dumps(report, allow_nan=False, indent=2)


def export_csv(report):
    return pd.DataFrame(report["comparison"]).to_csv(index=False)
