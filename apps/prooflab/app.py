"""Browse saved ProofLab runs; the release CLI remains the source of truth."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "docs/14-ai-evaluation-release-framework/evaluation.json"

st.set_page_config(page_title="ProofLab | AI Evaluation", page_icon="🧪", layout="wide")
st.title("ProofLab")
st.caption("AI evaluation and release evidence · synthetic benchmark v1")
paths = [SAMPLE] + sorted((ROOT / ".prooflab").glob("*/report.json"), reverse=True)
available = [p for p in paths if p.exists()]
if not available:
    st.info("Run python -m ai_engineering.prooflab to create the first report.")
    st.stop()
path = st.selectbox("Experiment", available, format_func=lambda p: "Bundled offline baseline" if p == SAMPLE else p.parent.name)
report = json.loads(path.read_text())
st.caption(f"Backend: {report['backend']} · Run: {report['run_id']}")
rows = report["cases"]
gate = report["gate"]
a, b, c, d = st.columns(4)
a.metric("Release gate", "PASS" if gate["passed"] else "BLOCKED")
b.metric("Cases passed", f"{sum(r['status']=='passed' for r in rows)}/{len(rows)}")
c.metric("Critical failures", gate["critical_failures"])
d.metric("Execution errors", gate["execution_errors"])
for issue in gate["issues"]:
    st.error(issue)
frame = pd.DataFrame([{"Metric": k, "Rate": v["value"], "Passed": v["numerator"], "Applicable": v["denominator"]}
                      for k,v in report["metrics"].items()])
st.subheader("Evaluation metrics")
st.bar_chart(frame.set_index("Metric")["Rate"], horizontal=True)
st.dataframe(frame, hide_index=True, use_container_width=True)
if report.get("latency"):
    st.subheader("Latency by suite (milliseconds)")
    st.dataframe(pd.DataFrame([{"Suite": k, **v} for k,v in report["latency"].items()]), hide_index=True)
st.subheader("Case explorer")
suite = st.selectbox("Suite", ["All", "formless", "rag", "toolpilot", "bridgekit"])
status = st.multiselect("Status", sorted({r["status"] for r in rows}), default=["failed"] if any(r["status"]=="failed" for r in rows) else [])
filtered = [r for r in rows if (suite == "All" or r["suite"] == suite) and (not status or r["status"] in status)]
if filtered:
    st.dataframe(pd.DataFrame([{"ID": r["id"], "Suite": r["suite"], "Status": r["status"],
                                "Critical": r["critical"], "Latency (ms)": r["latency_ms"],
                                "Failed checks": ", ".join(k for k,v in r["checks"].items() if not v)} for r in filtered]),
                 hide_index=True, use_container_width=True)
    selected = st.selectbox("Inspect evidence", filtered, format_func=lambda r: r["id"])
    st.json(selected)
else:
    st.info("No matching cases.")
st.download_button("Download run JSON", json.dumps(report, indent=2, ensure_ascii=False), "prooflab-report.json", "application/json")
st.caption("Scores describe bundled synthetic cases; they are not production or human-evaluated LLM metrics.")
