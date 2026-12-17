"""Descriptive summaries from finite numeric observations."""

import numpy as np


def observations(values, minimum=1):
    result = np.asarray(list(values), dtype=float)
    if result.ndim != 1 or len(result) < minimum or not np.isfinite(result).all():
        raise ValueError(f"Expected at least {minimum} finite numeric observations.")
    return result


def summarize(values):
    data = observations(values)
    q1, median, q3 = np.percentile(data, [25, 50, 75])
    return dict(count=len(data), mean=float(data.mean()), median=float(median),
                minimum=float(data.min()), maximum=float(data.max()),
                q1=float(q1), q3=float(q3), iqr=float(q3-q1),
                sample_std=float(data.std(ddof=1)) if len(data) > 1 else None)
