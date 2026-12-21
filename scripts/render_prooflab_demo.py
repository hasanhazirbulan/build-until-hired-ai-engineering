"""Render ProofLab's real saved report and an injected critical-case regression."""
from copy import deepcopy
import json
from pathlib import Path

from ai_engineering.prooflab.gates import gate, metrics
from ai_engineering.prooflab.benchmark import DEFAULT_BENCHMARK
from scripts.render_daily_demos import draw_frame

ROOT = Path(__file__).resolve().parents[1]
target = ROOT / "docs/14-ai-evaluation-release-framework"
report = json.loads((target / "evaluation.json").read_text())
policy = json.loads(DEFAULT_BENCHMARK.with_name("gates.json").read_text())
regression = deepcopy(report)
case = next(c for c in regression["cases"] if c["critical"])
case["status"] = "failed"
case["checks"] = dict.fromkeys(case["checks"], False)
regression["metrics"] = metrics(regression["cases"])
blocked = gate(regression, policy, report)
overall = report["metrics"]["overall.case_pass_rate"]
steps = [
    ("Evaluate four previous projects using one benchmark", "$ python -m ai_engineering.prooflab",
     [f"Cases: {overall['denominator']}   Passed: {overall['numerator']}   Rate: {overall['value']:.1%}",
      f"Release gate: {'PASS' if report['gate']['passed'] else 'BLOCKED'}",
      f"Critical failures: {report['gate']['critical_failures']}",
      f"Execution errors: {report['gate']['execution_errors']}"], "MEASURED"),
    ("Inspect metrics with their real denominators", "report.json / metric summary",
     [f"{key}: {report['metrics'][key]['numerator']}/{report['metrics'][key]['denominator']} ({report['metrics'][key]['value']:.1%})" for key in
      ("formless.exact_match", "rag.recall_at_4", "rag.abstention", "toolpilot.route_accuracy", "bridgekit.protocol_accuracy")], "OFFLINE BASELINE"),
    ("Inject a critical failure into a copy of the report", "gate(regression, policy, baseline)",
     [f"Injected failure: {case['id']}", f"Release gate: {'PASS' if blocked['passed'] else 'BLOCKED'}",
      f"Critical failures: {blocked['critical_failures']}", blocked["issues"][0],
      "Original report is unchanged."], "REGRESSION TEST"),
]
frames = [draw_frame("ProofLab", "14", *step[:3], i, len(steps), step[3]) for i,step in enumerate(steps)]
frames[0].save(target/"demo.gif", save_all=True, append_images=frames[1:], duration=[3200,4200,4200], loop=0, optimize=True)
