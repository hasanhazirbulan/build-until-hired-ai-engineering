"""Compute Pearson or Spearman correlation for a paired sample."""

from scipy import stats

from .descriptive import observations

METHODS = {"pearson": stats.pearsonr, "spearman": stats.spearmanr}


def calculate_correlation(x, y, method="pearson"):
    if method not in METHODS:
        raise ValueError("Choose pearson or spearman.")
    left, right = observations(x, 3), observations(y, 3)
    if len(left) != len(right):
        raise ValueError("Paired samples must have equal length.")
    if len(set(left)) < 2 or len(set(right)) < 2:
        raise ValueError("Correlation is undefined for a constant sample.")
    coefficient, p_value = METHODS[method](left, right)
    return dict(method=method, coefficient=float(coefficient), p_value=float(p_value),
                count=len(left))
