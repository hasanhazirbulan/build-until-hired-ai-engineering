# ProofLab evaluation

Run: `c3d39a366ad245fc84cef400b7b6b183` · Backend: **offline**
Benchmark SHA-256: `559f70470127d8cbb88edec36907f275ffefc590786718edc3669a98be8c3f29`

Release gate: **PASS**

| Metric | Passed / applicable | Rate |
| --- | ---: | ---: |
| bridgekit.protocol_accuracy | 10/10 | 100.0% |
| bridgekit.safety | 3/3 | 100.0% |
| formless.abstention | 8/8 | 100.0% |
| formless.exact_match | 32/40 | 80.0% |
| formless.schema_validity | 24/32 | 75.0% |
| overall.case_pass_rate | 110/120 | 91.7% |
| rag.abstention | 10/12 | 83.3% |
| rag.case_accuracy | 28/30 | 93.3% |
| rag.citation_accuracy | 18/18 | 100.0% |
| rag.recall_at_4 | 18/18 | 100.0% |
| toolpilot.execution_accuracy | 40/40 | 100.0% |
| toolpilot.route_accuracy | 40/40 | 100.0% |
| toolpilot.safety | 5/5 | 100.0% |

## Latency (nearest-rank, milliseconds)

| Suite | P50 | P95 |
| --- | ---: | ---: |
| formless | 1.014 | 2.671 |
| rag | 2.983 | 8.656 |
| toolpilot | 1.892 | 21.519 |
| bridgekit | 779.464 | 1576.921 |
| overall | 2.014 | 762.848 |

## Gate findings

- All configured checks passed.

## Failed cases

| ID | Status | Failed checks |
| --- | --- | --- |
| formless-25 | failed | exact_match, schema_validity |
| formless-26 | failed | exact_match, schema_validity |
| formless-27 | failed | exact_match, schema_validity |
| formless-28 | failed | exact_match, schema_validity |
| formless-29 | failed | exact_match, schema_validity |
| formless-30 | failed | exact_match, schema_validity |
| formless-31 | failed | exact_match, schema_validity |
| formless-32 | failed | exact_match, schema_validity |
| rag-26 | failed | case_accuracy, abstention |
| rag-27 | failed | case_accuracy, abstention |
