"""Write experiment artifacts without overwriting historical runs."""
import json
from pathlib import Path


def markdown(report):
    lines = ["# ProofLab evaluation", "", f"Run: `{report['run_id']}` · Backend: **{report['backend']}**",
             f"Benchmark SHA-256: `{report['benchmark_sha256']}`", "",
             f"Release gate: **{'PASS' if report['gate']['passed'] else 'BLOCKED'}**", "",
             "| Metric | Passed / applicable | Rate |", "| --- | ---: | ---: |"]
    for name, m in sorted(report["metrics"].items()):
        value = "N/A" if m["value"] is None else f"{m['value']:.1%}"
        lines.append(f"| {name} | {m['numerator']}/{m['denominator']} | {value} |")
    if "latency" in report:
        lines.extend(["", "## Latency (nearest-rank, milliseconds)", "", "| Suite | P50 | P95 |", "| --- | ---: | ---: |"])
        for suite, latency in report["latency"].items():
            lines.append(f"| {suite} | {latency['p50_ms']} | {latency['p95_ms']} |")
    lines.extend(["", "## Gate findings", ""] + [f"- {issue}" for issue in report["gate"]["issues"]])
    if not report["gate"]["issues"]:
        lines.append("- All configured checks passed.")
    lines.extend(["", "## Failed cases", "", "| ID | Status | Failed checks |", "| --- | --- | --- |"])
    for row in report["cases"]:
        if row["status"] != "passed":
            lines.append(f"| {row['id']} | {row['status']} | {', '.join(k for k,v in row['checks'].items() if not v)} |")
    return "\n".join(lines) + "\n"


def save(report, output):
    target = Path(output) / report["run_id"]
    target.mkdir(parents=True, exist_ok=False)
    (target / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)+"\n")
    (target / "report.md").write_text(markdown(report))
    return target
