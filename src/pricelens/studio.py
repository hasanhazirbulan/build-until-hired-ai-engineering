"""Compare regressors on training folds and calibrate intervals independently."""

import math

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

MODELS = {
    "Median baseline": lambda seed: DummyRegressor(strategy="median"),
    "Linear regression": lambda seed: LinearRegression(),
    "Ridge": lambda seed: Ridge(),
    "Decision tree": lambda seed: DecisionTreeRegressor(max_depth=6, random_state=seed),
    "Random forest": lambda seed: RandomForestRegressor(n_estimators=60, max_depth=9, random_state=seed),
    "Gradient boosting": lambda seed: HistGradientBoostingRegressor(max_iter=80, random_state=seed),
}


def demo_data():
    rng = np.random.default_rng(42)
    size = 600
    area = rng.uniform(40, 220, size)
    age = rng.integers(0, 55, size)
    district = rng.choice(["Central", "Coastal", "Outer"], size)
    price = (45_000 + 1400 * area - 900 * age
             + 70_000 * (district == "Central") + 32_000 * (district == "Coastal")
             + rng.normal(0, 14_000, size))
    frame = pd.DataFrame(dict(area=area, age=age, district=district, price=price.round(2)))
    frame.loc[::19, "area"] = np.nan
    return frame


def preprocessing(frame, *, dense=False):
    numbers = frame.select_dtypes(include="number").columns.tolist()
    categories = [column for column in frame if column not in numbers]
    return ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True),
                                  StandardScaler()), numbers),
        ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="__missing__"),
                                      OneHotEncoder(handle_unknown="ignore", max_categories=32,
                                                    sparse_output=not dense)), categories),
    ], sparse_threshold=0 if dense else 0.3, verbose_feature_names_out=True)


def normalize_features(frame):
    result = frame.copy()
    numeric = result.select_dtypes(include="number").columns
    if np.isinf(result[numeric].to_numpy(dtype=float, na_value=np.nan)).any():
        raise ValueError("Numeric features must not contain infinity.")
    for name in result.columns.difference(numeric):
        result[name] = result[name].map(lambda value: np.nan if pd.isna(value) else str(value))
    return result


def interval_radius(residuals, coverage):
    residuals = np.asarray(residuals, dtype=float)
    if (residuals.ndim != 1 or not len(residuals) or not np.isfinite(residuals).all()
            or (residuals < 0).any() or not 0 < coverage < 1):
        raise ValueError("Use finite nonnegative residuals and a coverage between zero and one.")
    rank = math.ceil((len(residuals) + 1) * coverage)
    if rank > len(residuals):
        raise ValueError("Calibration set is too small for this finite interval.")
    return float(np.partition(residuals, rank - 1)[rank - 1])


def fit_experiment(frame, target, models=tuple(MODELS), *, coverage=0.9, seed=42):
    if not frame.columns.is_unique or target not in frame or len(frame) < 40 or len(frame.columns) < 2:
        raise ValueError("Use at least 40 rows, unique columns, and a target plus one feature.")
    if not models or any(name not in MODELS for name in models):
        raise ValueError("Select at least one supported model.")
    y = pd.to_numeric(frame[target], errors="coerce").to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(y).all() or len(set(y)) < 2:
        raise ValueError("The target must contain finite numeric values and vary.")
    x = normalize_features(frame.drop(columns=target))
    train, remainder = train_test_split(np.arange(len(x)), test_size=0.4, random_state=seed)
    calibration, holdout = train_test_split(remainder, test_size=0.5, random_state=seed)
    folds = list(KFold(5, shuffle=True, random_state=seed).split(train))
    candidates = {}
    for name in dict.fromkeys(models):
        pipeline = make_pipeline(preprocessing(x, dense=True), MODELS[name](seed))
        fold_mae = -cross_val_score(pipeline, x.iloc[train], y[train], cv=folds,
                                    scoring="neg_mean_absolute_error", error_score="raise")
        candidates[name] = (pipeline, float(fold_mae.mean()), float(fold_mae.std()))
    winner = min(candidates, key=lambda name: (candidates[name][1], name))
    fitted = candidates[winner][0].fit(x.iloc[train], y[train])
    calibration_errors = np.abs(y[calibration] - fitted.predict(x.iloc[calibration]))
    radius = interval_radius(calibration_errors, coverage)
    actual = y[holdout]
    predicted = fitted.predict(x.iloc[holdout])
    errors = actual - predicted
    rows = [dict(actual=float(a), predicted=float(p), residual=float(e),
                 lower=float(p-radius), upper=float(p+radius), covered=bool(abs(e) <= radius))
            for a, p, e in zip(actual, predicted, errors)]
    report = dict(winner=winner, seed=seed, target=target,
                split=dict(train=len(train), calibration=len(calibration), holdout=len(holdout)),
                comparison=[dict(model=name, cv_mae=mae, cv_mae_std=std)
                            for name, (_, mae, std) in sorted(candidates.items(), key=lambda row: row[1][1:])],
                holdout=dict(mae=float(mean_absolute_error(actual, predicted)),
                             rmse=float(mean_squared_error(actual, predicted)**0.5),
                             r2=float(r2_score(actual, predicted)),
                             coverage=float(np.mean(np.abs(errors) <= radius)),
                             requested_coverage=coverage, radius=radius, width=2 * radius, rows=rows))
    midpoint = np.median(predicted)
    report["error_slices"] = [
        dict(slice=label, rows=int(mask.sum()), mae=float(np.abs(errors[mask]).mean()),
             coverage=float(np.mean(np.abs(errors[mask]) <= radius)))
        for label, mask in (("At or below holdout median prediction", predicted <= midpoint),
                            ("Above holdout median prediction", predicted > midpoint))
        if mask.any()
    ]
    return report, fitted


def run(frame, target, models=tuple(MODELS), *, coverage=0.9, seed=42):
    return fit_experiment(frame, target, models, coverage=coverage, seed=seed)[0]


def predict(fitted, frame, radius):
    names = list(fitted.feature_names_in_)
    if not frame.columns.is_unique or set(names) - set(frame.columns):
        raise ValueError("Prediction input must contain the trained feature columns.")
    data = frame[names].copy()
    numeric = fitted.named_steps["columntransformer"].transformers_[0][2]
    for name in numeric:
        data[name] = pd.to_numeric(data[name], errors="raise")
    data = normalize_features(data)
    for name in set(names) - set(numeric):
        data[name] = data[name].astype(object)
    estimate = fitted.predict(data)
    return pd.DataFrame(dict(prediction=estimate, lower=estimate-radius, upper=estimate+radius),
                        index=frame.index)
