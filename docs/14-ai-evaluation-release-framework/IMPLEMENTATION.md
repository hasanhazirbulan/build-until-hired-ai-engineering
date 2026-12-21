# Implementation

1. Inspect the versioned JSONL cases and identify expected records, answerable questions, unsupported requests and MCP protocol checks.
2. Trace one case through benchmark.load, adapters.evaluate, runner.evaluate_cases and gates.metrics.
3. Run an offline experiment and inspect the JSON and Markdown artifacts. Check all applicable denominators.
4. Run again with the saved baseline and inspect the comparison. Change a copy of the benchmark; its digest must differ.
5. Mutate a copy of a critical case to failed, recompute metrics and confirm the gate blocks. Never alter the reference artifact itself.
6. Open the Streamlit dashboard and filter failed RAG cases. Explain why matching a quote is not sufficient for relevance.
7. Add a new case to a future benchmark version, update coverage/policy intentionally, and establish a new reference.

MVP: 120 versioned cases, actual four-project adapters, error/timeout handling, metrics, experiment tracking, dashboard and CI. No model training, deployment or production benchmark is claimed.
