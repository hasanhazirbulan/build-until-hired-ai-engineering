# Testing — ProofLab

Run after installing dashboard requirements:

```bash
python -m unittest discover -s tests/prooflab -v
python -m ai_engineering.prooflab --baseline docs/14-ai-evaluation-release-framework/evaluation.json
```

49 framework tests passed locally on Python 3.12, including actual MCP stdio, a real worker timeout, worker startup, malformed and missing metrics, zero denominators, unavailable model stubs, safety cases, regression and baseline compatibility, report persistence and the Streamlit AppTest filter. Model inference was not available; model-unavailability branches were tested with controlled stubs.

The 120-case run additionally performs ten real MCP operations and exercises actual earlier project implementations. Eight critical cases pass (five agent requests and three MCP errors). The full offline suite passes the configured release thresholds, with 110 passing cases and ten quality misses. The committed report is a reference, not a test fixture generated from expected outcomes.

The new CI job runs the framework suite and evaluates the same benchmark against the committed reference. Failed gates return exit 1. Reports are uploaded even when evaluation fails. This is a CI job, not a configured branch-protection rule or production deployment.

## Next tests

- More independently written, multilingual, adversarial and held-out examples.
- Repeat real-model evaluation using pinned model artifacts; explicitly record unavailable weights.
- Benchmark scale, process shutdown and cancellation across platforms.
- Check tool result semantics beyond routing and status.
