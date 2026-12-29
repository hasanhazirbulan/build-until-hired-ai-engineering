# Project progress

This page tracks what's implemented in the repository. Use each daily assessment to record your own practice and evidence.

| Day | Repository deliverable | Practice evidence to record |
| --- | --- | --- |
| 1 | [CSV profiling CLI and visual lesson](docs/01-dataset-inspector/README.md) | Manual counts versus the generated profile |
| 2 | [JSON contract validator and visual lesson](docs/02-validation/README.md) | Nine fixture issues mapped to rules and data rows |
| 3 | [Statistics and vector operations with visual lesson](docs/03-math/README.md) | Hand-calculated variance and scaling checked against CLI output |
| 4 | [Exact numeric retrieval and banking-text demo](docs/04-similarity-search/README.md) | Metric comparison and recall for a labeled query |
| 5 | [Asynchronous Data Collector](docs/05-asynchronous-data-collector/README.md) | Demonstrate bounded concurrency and retry behavior |
| 6 | [AI Utility Testing Framework](docs/06-ai-utility-testing-framework/README.md) | Demonstrate a reusable test harness for AI utilities |
| 7 | [Dataset Management API](docs/07-dataset-management-api/README.md) | Record requests, predict metric rankings, and verify persistence in the [daily assessment](docs/07-dataset-management-api/DAILY_ASSESSMENT.md) |
| 8 | [DataPolish](docs/08-automated-data-cleaning/README.md) | Compare cleaning previews, explain rule choices, and export CSV |
| 9 | [InsightLab](docs/09-sql-statistical-analysis/README.md) | Reconcile SQL totals, explain statistical tests, and export reports |
| 10 | [Formless AI](docs/10-local-llm-structured-output/README.md) | Compare extracted fields and reject invented values |
| 11 | [SourceLens](docs/11-mini-rag-system/README.md) | Verify citations, test abstention, and reproduce evaluation |
| 12 | [ToolPilot](docs/12-tool-calling-ai-agent/README.md) | Demonstrate read-only execution and rejected tool calls |
| 13 | [BridgeKit](docs/13-mcp-server/README.md) | Run MCP discovery, call tools and reject an unsafe dataset |
| 14 | [ProofLab](docs/14-ai-evaluation-release-framework/README.md) | Reproduce benchmark, inspect failures, and block a critical regression |
| 15 | [ModelBench](docs/15-classical-ml-modelbench/README.md) | Reproduce the baseline, check fold isolation, and explain the operating threshold |
| 16 | [PriceLens](docs/16-regression-pricelens/README.md) | Reconcile interval coverage and compare validation MAE |
| 17 | [FeatureForge](docs/17-feature-engineering-featureforge/README.md) | Trace derived columns and assess changes in validation F1 |
| 18 | [TuneLab](docs/18-hyperparameter-optimization-tunelab/README.md) | Resume a checkpoint and compare validation scores against runtime |
| 19 | [ClusterScope](docs/19-customer-segmentation-clusterscope/README.md) | Reproduce RFM, compare clusters, and interpret noise and stability |
| 20 | [AnomalyWatch](docs/20-anomaly-detection-anomalywatch/README.md) | Compare detectors under a shared temporal split and operating point |
| 21 | [ExplainML](docs/21-explainable-ai-explainml/README.md) | Reconcile SHAP contributions and compare local and global explanations |
| 22 | [TensorLab](docs/22-pytorch-tensorlab/README.md) | Reproduce broadcasting, storage, precision, and CPU timing experiments |

## Implementation evidence

- Days 20 and 21 passed 91 new local tests. The combined Day 15–21 run passed 285 tests.

- Day 19 passed 44 local tests. Together with Days 15–18, 194 tests passed. The demo compares five algorithms on 2,500 synthetic customers.

- Day 18 passed 43 local tests. Together with Days 15–17, 150 tests passed. The documented synthetic demo completed 90 search attempts and resumed after an initial checkpoint.

- Days 16 and 17 passed 73 local tests. All 34 ModelBench regression tests also passed in the same run.

- Day 15 passed all 34 local cases. On the bundled synthetic run the selected random forest scored 0.909 holdout F1 and 0.987 ROC-AUC.

- Day 14: 120 actual benchmark cases, 110 passed (91.7%), no critical failures or execution errors; offline release gate and comparable rerun passed. All 49 framework tests passed, including Streamlit AppTest. Live Ollama not verified; personal practice remains unassessed.

- Day 13: all 32 named subprocess MCP protocol subtests passed with SDK 1.29.0; five tools, three resources, two prompts. No remote/third-party host tested.
- Day 12: 23 local tests passed; six of six offline fixture routes/statuses matched. Live Ollama not tested.
- Day 10: 18 local tests passed; four of four baseline records/rejections matched. Live Ollama not tested.
- Existing unittest discovery: 59 tests run, 1 skipped (optional Streamlit), no failures on Python 3.12.

- Day 11's five-question offline fixture found the expected sources for all three answerable questions and abstained on both unsupported questions.

- Day 09 passed 27 local tests, including year switching in Streamlit. The 20 Day 08 pytest cases and all 59 discovered unittest cases also passed.

- Day 08 passed 20 pytest cases locally, including the Streamlit demo interaction. The 32 legacy unittest cases also passed.

- Days 01–04 existing unittest suite passed all 23 tests during Day 07 work.
- Day 07 modules and integration tests compiled locally. The API test dependencies could not be installed locally because PyPI DNS resolution failed. The [GitHub Actions run](https://github.com/hasanhazirbulan/build-until-hired-ai-engineering/actions/runs/49298126543) passed 31 API cases on Python 3.12 and all 23 legacy tests on each of Python 3.10, 3.12, and 3.14.
- Days 05–06 add nine unittest cases. All 32 standard-library tests passed locally, and both new demos ran successfully.
- Day 07 assumes one local worker. Authentication, multipart ingress limits and crash reconciliation are pending. See the [implementation notes](docs/07-dataset-management-api/IMPLEMENTATION.md).

Personal practice is tracked through the assessments. No personal completion was inferred from generated code or automated tests.

[Skill matrix](SKILL_MATRIX.md)
