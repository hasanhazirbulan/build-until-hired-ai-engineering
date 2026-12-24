"""Compare raw, engineered, and selected features using fold-local pipelines."""

from functools import partial

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_selection import SelectFromModel, SelectKBest, VarianceThreshold, mutual_info_classif
from sklearn.linear_model import Lasso, LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline

from src.pricelens.studio import normalize_features, preprocessing

SELECTORS = ("variance", "correlation", "mutual information", "L1")


def demo_data():
    rng = np.random.default_rng(42)
    size = 600
    visits = rng.integers(0, 48, size)
    spend = rng.uniform(0, 400, size)
    frame = pd.DataFrame(dict(visits=visits, spend=spend,
                              channel=rng.choice(["web", "mobile"], size),
                              joined=pd.date_range("2024-01-01", periods=size).astype(str),
                              constant=1))
    frame["converted"] = np.where(spend / np.maximum(visits, 1) + rng.normal(0, 5, size) > 18,
                                  "yes", "no")
    frame.loc[::13, "spend"] = np.nan
    return frame


class FeatureEngineering(BaseEstimator, TransformerMixin):
    def __init__(self, numeric=(), dates=()):
        self.numeric = numeric
        self.dates = dates

    def fit(self, frame, y=None):
        self.transform(frame)
        return self

    def transform(self, frame):
        result = frame.copy()
        derived = {}
        for name in self.numeric:
            values = pd.to_numeric(frame[name], errors="coerce")
            derived[f"{name}__log"] = np.sign(values) * np.log1p(values.abs())
            derived[f"{name}__missing"] = values.isna().astype(int)
        if len(self.numeric) >= 2:
            first, second = self.numeric[:2]
            a, b = (pd.to_numeric(frame[name], errors="coerce").astype(float) for name in (first, second))
            derived[f"{first}__per__{second}"] = (a / b.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
            derived[f"{first}__x__{second}"] = (a * b).replace([np.inf, -np.inf], np.nan)
        for name in self.dates:
            date = pd.to_datetime(frame[name], errors="coerce", utc=True, format="mixed")
            derived[f"{name}__year"] = date.dt.year
            derived[f"{name}__month"] = date.dt.month
            derived[f"{name}__weekday"] = date.dt.dayofweek
        if set(derived).intersection(frame.columns):
            raise ValueError("A derived feature collides with an existing column.")
        return result.assign(**derived)


class CorrelationFilter(BaseEstimator, TransformerMixin):
    def __init__(self, threshold=0.95):
        self.threshold = threshold

    def fit(self, values, y=None):
        from sklearn.utils.validation import check_array

        values = check_array(values)
        if not 0 < self.threshold <= 1:
            raise ValueError("Correlation threshold must be in (0, 1].")
        centered = values - values.mean(axis=0)
        norms = np.linalg.norm(centered, axis=0)
        self.support_ = np.zeros(values.shape[1], dtype=bool)
        for index in range(values.shape[1]):
            if not norms[index]:
                continue
            previous = np.flatnonzero(self.support_)
            similarities = (centered[:, previous].T @ centered[:, index]) / (norms[previous] * norms[index])
            self.support_[index] = not np.any(np.abs(similarities) >= self.threshold)
        if not self.support_.any():
            raise ValueError("Correlation filtering left no nonconstant features.")
        return self

    def transform(self, values):
        return values[:, self.support_]

    def get_support(self):
        return self.support_


def selection(method, seed, dimension):
    if method == "variance":
        return VarianceThreshold(0)
    if method == "correlation":
        return CorrelationFilter()
    if method == "mutual information":
        return SelectKBest(partial(mutual_info_classif, random_state=seed), k=min(8, dimension))
    if method == "L1":
        return SelectFromModel(Lasso(alpha=0.01, max_iter=5000),
                               threshold=1e-8)
    raise ValueError("Unknown selection method.")


def run(frame, target, positive, *, numeric=(), dates=(), method="correlation", seed=42):
    if not frame.columns.is_unique or target not in frame or frame[target].isna().any():
        raise ValueError("Choose a complete target and unique column names.")
    labels = frame[target].astype(str)
    if labels.nunique() != 2 or positive not in set(labels):
        raise ValueError("Choose a binary target and its positive label.")
    x = normalize_features(frame.drop(columns=target))
    if not len(x.columns) or not set((*numeric, *dates)) <= set(x.columns):
        raise ValueError("Use at least one feature and select recipe columns from the predictors.")
    if method not in SELECTORS:
        raise ValueError("Choose a supported selector.")
    y = (labels == positive).astype(int).to_numpy()
    if np.bincount(y, minlength=2).min() < 8:
        raise ValueError("Each class needs at least eight rows.")
    train, holdout = train_test_split(np.arange(len(x)), test_size=0.2, stratify=y, random_state=seed)
    folds = list(StratifiedKFold(5, shuffle=True, random_state=seed).split(train, y[train]))
    recipe = FeatureEngineering(tuple(numeric), tuple(dates))

    def build(data, variant):
        steps = []
        if variant != "Raw":
            steps.append(("engineer", recipe))
            data = recipe.transform(data)
        steps.append(("preprocess", preprocessing(data, dense=True)))
        if variant == "Selected":
            steps.append(("select", selection(method, seed, len(data.columns))))
        steps.append(("model", LogisticRegression(max_iter=1000, random_state=seed)))
        return Pipeline(steps)

    comparison = []
    for variant in ("Raw", "Engineered", "Selected"):
        fold_scores = []
        for fit, validation in folds:
            pipeline = build(x.iloc[train[fit]], variant)
            pipeline.fit(x.iloc[train[fit]], y[train[fit]])
            predicted = pipeline.predict(x.iloc[train[validation]])
            fold_scores.append(f1_score(y[train[validation]], predicted, zero_division=0))
        comparison.append(dict(experiment=variant, cv_f1=float(np.mean(fold_scores)),
                               cv_f1_std=float(np.std(fold_scores))))
    winner = max(comparison, key=lambda row: row["cv_f1"])["experiment"]
    fitted = build(x.iloc[train], winner).fit(x.iloc[train], y[train])
    probabilities = fitted.predict_proba(x.iloc[holdout])[:, 1]
    predicted = probabilities >= 0.5
    feature_names = fitted.named_steps["preprocess"].get_feature_names_out()
    if "select" in fitted.named_steps:
        feature_names = feature_names[fitted.named_steps["select"].get_support()]
    return dict(winner=winner, comparison=comparison, selector=method,
                derived_features=[name for name in recipe.transform(x.iloc[train]).columns if name not in x],
                final_features=feature_names.tolist(),
                model_coefficients=[dict(feature=name, absolute_coefficient=float(weight))
                                    for name, weight in zip(feature_names,
                                                            abs(fitted.named_steps["model"].coef_[0]), strict=True)],
                holdout=dict(rows=len(holdout), f1=float(f1_score(y[holdout], predicted, zero_division=0)),
                             accuracy=float(accuracy_score(y[holdout], predicted)),
                             roc_auc=float(roc_auc_score(y[holdout], probabilities))))
