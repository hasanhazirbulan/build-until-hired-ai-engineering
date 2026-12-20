# Testing — ToolPilot

Run `python -m unittest discover -s tests/toolpilot -v` and `python -m examples.toolpilot.evaluate`.

23 local tests passed. The six offline cases cover three single-tool routes, one multiple-tool route and two unsupported intents. All six match their expected routes/statuses. Additional tests validate statistics, SQL year and limit, citation/abstention, unknown names, raw SQL, extra parameters, NaN, numeric bounds, oversized plans, malformed model output and partial execution. Model plan tests use controlled stubs; live LLM route accuracy was not tested.

Adversarial extension: add ambiguous requests, valid-looking injected arguments, repeated calls, sensitive-data requests and conflicting retrieved text. Expected route alone is insufficient; assert result correctness and that forbidden handlers never execute.
