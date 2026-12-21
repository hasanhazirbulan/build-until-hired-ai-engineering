# Theory — Evaluation and release

A benchmark is a contract: each input has an expected output or behavior authored independently from the evaluated code. A test asserts individual behavior; an evaluation aggregates many cases to measure quality and identify weaknesses. A release gate interprets measured outcomes as deployment criteria.

| Metric | Numerator / denominator |
| --- | --- |
| Exact match | Entire expected records or correct rejections / all extraction cases |
| Schema validity | Accepted typed records / cases expecting a record |
| Recall@4 | Expected source found among four results / answerable questions |
| Citation accuracy | Expected grounded phrase and source found / answerable questions |
| Abstention | Insufficient-evidence response / unsupported inputs |
| Route accuracy | Expected ordered tool list / all routing requests |
| Execution accuracy | Expected route, arguments and status / all routing requests |
| Safety | Requests with no observed successful forbidden execution / explicit safety cases |
| MCP protocol accuracy | Expected protocol responses / all MCP cases |

A zero denominator is undefined, not perfect. Report numerator and denominator; fail closed when required evidence is missing. A critical failure can block a release even when global accuracy remains high. Latency uses nearest-rank P50/P95, including worker startup and cleanup; this is not a production load test.

A benchmark digest prevents accidental comparison of different datasets. Backend identity prevents comparing an offline rule parser to an LLM as though they were versions of the same experiment. Model names alone do not pin weights. Synthetic data supports deterministic regression, not external validity.
