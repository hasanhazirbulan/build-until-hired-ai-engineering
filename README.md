# Build Until Hired — AI Engineer Edition

Python projects for dataset profiling, validation, vector retrieval, local dataset management, structured LLM output, tool calling, MCP and evaluation release gates. All sample data is synthetic. The Day 01–04 CLI uses the Python 3.10+ standard library.

| Day | Project | Practice | Workbook |
| --- | --- | --- | --- |
| 1 | [AI Dataset Inspector](docs/01-dataset-inspector/README.md) | Profile a CSV and quantify target imbalance | [Day 1 workbook](docs/01-dataset-inspector/WORKBOOK.md) |
| 2 | [Dataset Validation Engine](docs/02-validation/README.md) | Enforce a JSON data contract and report every violation | [Day 2 workbook](docs/02-validation/WORKBOOK.md) |
| 3 | [Mathematical Operations Library](docs/03-math/README.md) | Implement statistics, scaling, distances, and similarity | [Day 3 workbook](docs/03-math/WORKBOOK.md) |
| 4 | [Similarity Search Engine](docs/04-similarity-search/README.md) | Rank vectors by cosine similarity or Euclidean distance | [Day 4 workbook](docs/04-similarity-search/WORKBOOK.md) |
| 5 | [Asynchronous Data Collector](docs/05-asynchronous-data-collector/README.md) | Collect JSON with bounded concurrency and retries | [Day 5 workbook](docs/05-asynchronous-data-collector/WORKBOOK.md) |
| 6 | [AI Utility Testing Framework](docs/06-ai-utility-testing-framework/README.md) | Run reusable deterministic regression cases | [Day 6 workbook](docs/06-ai-utility-testing-framework/WORKBOOK.md) |
| 7 | [Dataset Management API](docs/07-dataset-management-api/README.md) | Upload, profile, validate, and search stored datasets | [Day 7 workbook](docs/07-dataset-management-api/WORKBOOK.md) |
| 8 | [DataPolish](docs/08-automated-data-cleaning/README.md) | Clean datasets in a Streamlit workspace | [Day 8 workbook](docs/08-automated-data-cleaning/WORKBOOK.md) |
| 9 | [InsightLab](docs/09-sql-statistical-analysis/README.md) | Analyze sales with SQLite and test statistical assumptions | [Day 9 workbook](docs/09-sql-statistical-analysis/WORKBOOK.md) |
| 10 | [Formless AI](docs/10-local-llm-structured-output/README.md) | Extract job postings into validated local JSON | [Day 10 workbook](docs/10-local-llm-structured-output/WORKBOOK.md) |
| 11 | [SourceLens](docs/11-mini-rag-system/README.md) | Ask local documents and inspect cited evidence | [Day 11 workbook](docs/11-mini-rag-system/WORKBOOK.md) |
| 12 | [ToolPilot](docs/12-tool-calling-ai-agent/README.md) | Route to typed, read-only tools and inspect traces | [Day 12 workbook](docs/12-tool-calling-ai-agent/WORKBOOK.md) |
| 13 | [BridgeKit](docs/13-mcp-server/README.md) | Expose existing projects through MCP stdio | [Day 13 workbook](docs/13-mcp-server/WORKBOOK.md) |
| 14 | [ProofLab](docs/14-ai-evaluation-release-framework/README.md) | Evaluate earlier projects with 120 benchmark cases and release gates | [Day 14 workbook](docs/14-ai-evaluation-release-framework/WORKBOOK.md) |
| 15 | [ModelBench](docs/15-classical-ml-modelbench/README.md) | Compare classical classifiers and evaluate the winner on holdout | [Day 15 workbook](docs/15-classical-ml-modelbench/WORKBOOK.md) |
| 16 | [PriceLens](docs/16-regression-pricelens/README.md) | Compare regressors and calibrate price prediction intervals | [Day 16 workbook](docs/16-regression-pricelens/WORKBOOK.md) |
| 17 | [FeatureForge](docs/17-feature-engineering-featureforge/README.md) | Compare raw, engineered, and selected features within shared folds | [Day 17 workbook](docs/17-feature-engineering-featureforge/WORKBOOK.md) |
| 18 | [TuneLab](docs/18-hyperparameter-optimization-tunelab/README.md) | Compare hyperparameter searches and resume SQLite studies | [Day 18 workbook](docs/18-hyperparameter-optimization-tunelab/WORKBOOK.md) |
| 19 | [ClusterScope](docs/19-customer-segmentation-clusterscope/README.md) | Compare customer clusters, noise, and stability | [Day 19 workbook](docs/19-customer-segmentation-clusterscope/WORKBOOK.md) |
| 20 | [AnomalyWatch](docs/20-anomaly-detection-anomalywatch/README.md) | Score chronological anomalies with validation-only cutoffs | [Day 20 workbook](docs/20-anomaly-detection-anomalywatch/WORKBOOK.md) |
| 21 | [ExplainML](docs/21-explainable-ai-explainml/README.md) | Inspect global, local, and what-if model explanations | [Day 21 workbook](docs/21-explainable-ai-explainml/WORKBOOK.md) |
| 22 | [TensorLab](docs/22-pytorch-tensorlab/README.md) | Inspect broadcasting, tensor views, dtype precision, and runtime | [Day 22 workbook](docs/22-pytorch-tensorlab/WORKBOOK.md) |

The Day 01–04 guides each include a chart generated from the project examples, a Mermaid diagram, and guides for theory, research, implementation, testing, common mistakes, and daily assessment. Exercises, explained solutions, interview questions, and workbooks are linked from each daily README.

[Project progress](PROGRESS.md) · [Skill matrix](SKILL_MATRIX.md)

```bash
python3 -m ai_engineering inspect examples/customers.csv --target churn
python3 -m ai_engineering validate examples/customers.csv examples/customers.schema.json
python3 -m ai_engineering math 1 2 3
python3 -m ai_engineering search examples/vectors.csv 1 0 --k 2
python3 -m examples.similarity_search_demo
python3 -m examples.async_collector_demo
python3 -m ai_engineering.testing
python3 -m unittest discover -s tests -v
```

The CLI writes JSON to stdout. Exit code `0` means success, `1` means a readable dataset failed validation, and `2` means the command could not complete. Error diagnostics go to stderr. GitHub Actions runs the same test suite against Python 3.10, 3.12, and 3.14 on pushes and pull requests.

## Project retrospective

**Problem.** AI prototypes often skip repeatable data checks and evaluation.

**Engineering decision & trade-off.** Build reusable data and math primitives, then compose them into APIs and cited retrieval with synthetic fixtures.

**What changed / evidence.** The sequence spans CSV profiling, vector search, local cleaning, SQL, structured extraction, RAG, tool calling and MCP; each daily example defines its evidence. No aggregate production business outcome.

**What I would do differently today.** Set measurable evaluation criteria before each project, track baselines, and add scale and failure-mode tests.


## Run the Dataset Management API

[Quickstart and learning materials](docs/07-dataset-management-api/README.md)

```bash
python -m pip install -r requirements-test.txt
python -m uvicorn ai_engineering.api.main:app
python -m pytest tests/api -q
```

Explore the API at [localhost:8000/docs](http://127.0.0.1:8000/docs). See the [progress log](PROGRESS.md) for verification and limitations.
