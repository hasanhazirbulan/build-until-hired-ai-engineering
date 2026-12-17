"""Two-sided Welch test for independent groups."""

import math

from scipy import stats

from .descriptive import observations


def welch_test(left, right, alpha=0.05):
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between zero and one.")
    first, second = observations(left, 2), observations(right, 2)
    if first.var() == 0 and second.var() == 0:
        raise ValueError("At least one group must have variation.")
    result = stats.ttest_ind(first, second, equal_var=False)
    interval = result.confidence_interval(confidence_level=1 - alpha)
    if not all(map(math.isfinite, (result.statistic, result.pvalue, interval.low, interval.high))):
        raise ValueError("The test did not yield finite statistics.")
    return dict(statistic=float(result.statistic), p_value=float(result.pvalue), alpha=alpha,
                reject_null=bool(result.pvalue < alpha), mean_difference=float(first.mean()-second.mean()),
                confidence_interval=[float(interval.low), float(interval.high)],
                group_sizes=[len(first), len(second)])


def conversion_test(control_successes, control_total, variant_successes, variant_total, alpha=0.05):
    """Test equality of two independent conversion proportions."""
    counts = (control_successes, control_total, variant_successes, variant_total)
    if any(type(value) is not int for value in counts):
        raise ValueError("Conversion counts must be integers.")
    if not (0 <= control_successes <= control_total and 0 <= variant_successes <= variant_total
            and control_total > 0 and variant_total > 0 and 0 < alpha < 1):
        raise ValueError("Invalid conversion counts or significance level.")
    pooled = (control_successes + variant_successes) / (control_total + variant_total)
    if min(control_total * pooled, control_total * (1 - pooled),
           variant_total * pooled, variant_total * (1 - pooled)) < 5:
        raise ValueError("The normal approximation requires at least five expected outcomes per cell.")
    control, variant = control_successes / control_total, variant_successes / variant_total
    difference = variant - control
    error = math.sqrt(pooled * (1 - pooled) * (1 / control_total + 1 / variant_total))
    z_score = difference / error
    p_value = float(2 * stats.norm.sf(abs(z_score)))
    return dict(control_rate=control, variant_rate=variant, absolute_lift=difference,
                z_score=z_score, p_value=p_value, alpha=alpha, reject_null=p_value < alpha)
