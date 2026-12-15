"""Explicit, deterministic cleaning and quality reporting."""

import csv
from dataclasses import dataclass, field
from io import BytesIO, StringIO
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

MAX_BYTES = 5_000_000
MAX_EXPANDED_BYTES = 50_000_000


def load_table(name, content):
    if not content or len(content) > MAX_BYTES:
        raise ValueError("Upload a nonempty file up to 5 MB.")
    extension = Path(name).suffix.lower()
    if extension == ".csv":
        source = StringIO(content.decode("utf-8-sig"), newline="")
        reader = csv.reader(source, strict=True)
        header = next(reader, [])
        if not header or any(not name.strip() for name in header) or len(set(header)) != len(header):
            raise ValueError("CSV headers must be nonempty and unique.")
        for row in reader:
            if row and len(row) != len(header):
                raise ValueError(f"CSV row ending at line {reader.line_num} has the wrong width.")
        source.seek(0)
        return pd.read_csv(source, dtype="string")
    if extension == ".xlsx":
        with zipfile.ZipFile(BytesIO(content)) as book:
            if sum(member.file_size for member in book.infolist()) > MAX_EXPANDED_BYTES:
                raise ValueError("The workbook expands beyond 50 MB.")
        return pd.read_excel(BytesIO(content), engine="openpyxl", dtype="string")
    raise ValueError("Choose a CSV or XLSX file.")


@dataclass(frozen=True)
class Rules:
    normalize: tuple[str, ...] = ()
    conversions: dict[str, str] = field(default_factory=dict)
    missing: dict[str, str] = field(default_factory=dict)
    constants: dict[str, str] = field(default_factory=dict)
    deduplicate: bool = False
    outlier_columns: tuple[str, ...] = ()
    outlier_method: str = "iqr"
    outlier_action: str = "report"


def conversion(series, kind):
    if kind == "number":
        values = pd.to_numeric(series, errors="coerce")
        return values.astype("Float64").where(np.isfinite(values))
    if kind == "date":
        return pd.to_datetime(series, errors="coerce", format="ISO8601", utc=True)
    if kind == "text":
        return series.astype("string")
    raise ValueError(f"Unknown conversion: {kind}")


def outliers(series, method):
    numbers = conversion(series, "number")
    observed = numbers.dropna().astype(float)
    if observed.empty:
        return pd.Series(False, index=series.index)
    if method == "iqr":
        q1, q3 = np.percentile(observed, [25, 75])
        center, radius = (q1 + q3) / 2, 2 * (q3 - q1)
    elif method == "zscore":
        center, radius = observed.mean(), 3 * observed.std(ddof=0)
    else:
        raise ValueError(f"Unknown outlier method: {method}")
    return ((numbers - center).abs() > radius).fillna(False)


def profile(frame, rules=Rules()):
    cells = frame.size
    missing = int(frame.isna().sum().sum())
    duplicates = int(frame.duplicated().sum()) if cells else 0
    invalid = sum(int((frame[name].notna() & conversion(frame[name], kind).isna()).sum())
                  for name, kind in rules.conversions.items())
    flagged = sum(int(outliers(frame[name], rules.outlier_method).sum())
                  for name in rules.outlier_columns)
    completeness = 1 - missing / max(cells, 1)
    uniqueness = 1 - duplicates / max(len(frame), 1)
    validity = 1 - invalid / max(cells, 1)
    return dict(rows=len(frame), columns=len(frame.columns), missing=missing, duplicates=duplicates,
                invalid_formats=invalid, potential_outliers=flagged,
                completeness=round(completeness * 100, 1), uniqueness=round(uniqueness * 100, 1),
                validity=round(validity * 100, 1),
                quality_score=round((completeness + uniqueness + validity) * 100 / 3, 1))


def _fill(series, strategy, constant):
    if not series.isna().any():
        return series
    if strategy == "forward":
        return series.ffill()
    if strategy == "constant":
        value = constant
        if pd.api.types.is_numeric_dtype(series):
            value = float(constant)
            if not np.isfinite(value):
                raise ValueError("The numeric fill value must be finite.")
        elif pd.api.types.is_datetime64_any_dtype(series):
            value = pd.to_datetime(constant, format="ISO8601", utc=True)
    elif strategy in {"mean", "median"}:
        if not pd.api.types.is_numeric_dtype(series):
            raise ValueError("Mean and median require a numeric conversion.")
        value = getattr(series, strategy)()
    elif strategy == "mode":
        modes = series.mode()
        value = modes.iloc[0] if len(modes) else None
    else:
        raise ValueError(f"Unknown missing-value strategy: {strategy}")
    return series if value is None or pd.isna(value) else series.fillna(value)


def clean(original, rules, *, max_passes=32):
    """Clean to a fixed point or reject rules that fail to stabilize."""
    if original.columns.has_duplicates:
        raise ValueError("Column names must be unique.")
    if rules.outlier_action not in {"report", "drop"}:
        raise ValueError("Outlier action must be report or drop.")
    selected = set(rules.normalize) | rules.conversions.keys() | rules.missing.keys() | set(rules.outlier_columns)
    if missing := selected - set(original.columns):
        raise ValueError(f"Unknown columns: {sorted(missing)}")
    if any(rules.conversions.get(name) in {'number', 'date'} for name in rules.normalize):
        raise ValueError('Text normalization cannot be combined with numeric or date conversion.')
    frame = original.copy(deep=True)
    audit = []

    def record(operation, column, count):
        if count:
            audit.append(dict(operation=operation, column=column, count=int(count)))

    before = profile(frame, rules)
    for _ in range(max_passes):
        previous = frame.copy()
        for name in rules.normalize:
            old = frame[name].astype("string")
            new = old.str.strip().str.casefold().replace("", pd.NA)
            record("Normalize text", name, (~(old.eq(new).fillna(False) | (old.isna() & new.isna()))).sum())
            frame[name] = new
        for name, kind in rules.conversions.items():
            old = frame[name]
            new = conversion(old, kind)
            record("Invalid values converted to missing", name, (old.notna() & new.isna()).sum())
            if old.dtype != new.dtype:
                record("Column type converted", name, 1)
            frame[name] = new
        for name, strategy in rules.missing.items():
            if strategy == "drop":
                count = frame[name].isna().sum()
                frame = frame.dropna(subset=[name])
                record("Drop rows with missing values", name, count)
            else:
                old = frame[name]
                frame[name] = _fill(old, strategy, rules.constants.get(name, ""))
                record("Fill missing values", name, (old.isna() & frame[name].notna()).sum())
        if rules.deduplicate:
            count = len(frame)
            frame = frame.drop_duplicates()
            record("Drop duplicate rows", None, count - len(frame))
        if rules.outlier_action == "drop":
            flags = pd.Series(False, index=frame.index)
            for name in rules.outlier_columns:
                flags |= outliers(frame[name], rules.outlier_method)
            record("Drop potential outlier rows", None, flags.sum())
            frame = frame.loc[~flags]
        if frame.equals(previous):
            return frame, {"before": before, "after": profile(frame, rules), "changes": audit}
    raise ValueError("These rules did not stabilize. Try fewer or less aggressive rules.")


def advise(report):
    suggestions = []
    if report["missing"]:
        suggestions.append("Inspect missing values by column before choosing an imputation strategy.")
    if report["duplicates"]:
        suggestions.append("Confirm whether repeated rows represent distinct events before removing them.")
    if report["invalid_formats"]:
        suggestions.append("Review values that cannot be converted before applying the selected types.")
    if report["potential_outliers"]:
        suggestions.append("Review potential outliers in context before deleting any rows.")
    return suggestions or ["No issues detected under the current rules."]
