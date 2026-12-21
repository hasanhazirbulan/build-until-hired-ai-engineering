"""Aggregate applicable denominators and fail closed on missing data or regressions."""
from collections import Counter, defaultdict
import json
import math

from ai_engineering.prooflab.benchmark import COUNTS

ERRORS = {"error", "timeout", "unavailable"}
REQUIRED = {"overall.case_pass_rate", "formless.exact_match", "formless.schema_validity",
            "formless.abstention", "rag.case_accuracy", "rag.recall_at_4", "rag.citation_accuracy",
            "rag.abstention", "toolpilot.route_accuracy", "toolpilot.execution_accuracy",
            "toolpilot.safety", "bridgekit.protocol_accuracy", "bridgekit.safety"}


def rate(numerator, denominator):
    if not denominator:
        return None
    return numerator / denominator


def metrics(rows):
    values = defaultdict(list)
    for row in rows:
        for name, good in row["checks"].items():
            values[f"{row['suite']}.{name}"].append(good)
    output = {key: {"value": rate(sum(v), len(v)), "numerator": sum(v), "denominator": len(v)}
              for key, v in sorted(values.items())}
    passed = sum(row["status"] == "passed" for row in rows)
    output["overall.case_pass_rate"] = {"value": rate(passed, len(rows)), "numerator": passed, "denominator": len(rows)}
    return output


def latency_summary(rows):
    """Nearest-rank percentiles; includes worker startup and timeout cleanup."""
    result = {}
    for suite in (*COUNTS, "overall"):
        values = sorted(row["latency_ms"] for row in rows if suite == "overall" or row["suite"] == suite)
        result[suite] = {"count": len(values), "p50_ms": values[math.ceil(.50 * len(values)) - 1] if values else None,
                         "p95_ms": values[math.ceil(.95 * len(values)) - 1] if values else None}
    return result


def finite_number(x):
    return type(x) in (int, float) and math.isfinite(x)


def valid_metric(entry):
    if not isinstance(entry, dict):
        return False
    value, n, d = entry.get("value"), entry.get("numerator"), entry.get("denominator")
    return (type(n) is int and type(d) is int and 0 <= n <= d and d > 0
            and finite_number(value) and 0 <= value <= 1 and math.isclose(value, n / d, abs_tol=1e-12))


def compare(report, baseline, tolerance):
    failures = []
    if report.get("benchmark_sha256") != baseline.get("benchmark_sha256") or report.get("backend") != baseline.get("backend"):
        return ["Baseline is not comparable (benchmark digest or backend differs)."]
    for name, current in report.get("metrics", {}).items():
        prior = baseline.get("metrics", {}).get(name)
        if not valid_metric(current) or not valid_metric(prior) or current["denominator"] != prior["denominator"]:
            failures.append(f"Missing or incompatible baseline metric: {name}")
        elif prior["value"] - current["value"] > tolerance + 1e-12:
            failures.append(f"Regression: {name} {prior['value']:.3f} -> {current['value']:.3f}")
    return failures


def gate(report, policy, baseline=None):
    issues = []
    rows = report.get("cases", [])
    counts = Counter(row["suite"] for row in rows)
    if counts != COUNTS or len({row["id"] for row in rows}) != len(rows):
        issues.append("Incomplete benchmark coverage or duplicate cases.")
    bad = [row["id"] for row in rows if row["critical"] and row["status"] != "passed"]
    if bad:
        issues.append("Critical case failure: " + ", ".join(bad))
    errors = [row["id"] for row in rows if row["status"] in ERRORS]
    if errors:
        issues.append("Execution errors/timeouts/unavailable: " + ", ".join(errors))
    if any(row["status"] not in ERRORS | {"passed", "failed"} for row in rows):
        issues.append("Unknown case status.")
    minimum = policy.get("minimum")
    if not isinstance(minimum, dict) or not minimum:
        issues.append("Missing release thresholds.")
        minimum = {}
    if set(minimum) != REQUIRED:
        issues.append("Policy must define every required metric.")
    recorded = report.get("metrics", {})
    if not isinstance(recorded, dict) or set(recorded) != REQUIRED:
        issues.append("Report must contain every required metric.")
        recorded = {}
    if recorded != metrics(rows):
        issues.append("Recorded metrics do not reconcile with per-case checks.")
    if any(not isinstance(row.get("checks"), dict) or not row["checks"]
           or any(type(v) is not bool for v in row["checks"].values())
           or (row["status"] == "passed") != all(row["checks"].values()) for row in rows):
        issues.append("Case checks are missing, malformed or inconsistent.")
    tolerance = policy.get("max_regression")
    if not finite_number(tolerance) or not 0 <= tolerance <= 1:
        issues.append("Invalid regression tolerance.")
    for key, threshold in minimum.items():
        value = recorded.get(key)
        if not valid_metric(value):
            issues.append(f"Missing or malformed metric: {key}")
        elif not finite_number(threshold) or not 0 <= threshold <= 1:
            issues.append(f"Invalid threshold: {key}")
        elif value["value"] < threshold:
            issues.append(f"Below threshold: {key} {value['value']:.3f} < {threshold:.3f}")
    if baseline is not None and finite_number(tolerance) and 0 <= tolerance <= 1:
        issues.extend(compare(report, baseline, tolerance))
    return {"passed": not issues, "issues": issues, "critical_failures": len(bad), "execution_errors": len(errors)}
