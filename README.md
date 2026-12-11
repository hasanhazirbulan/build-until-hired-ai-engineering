# Build Until Hired — AI Engineer Edition

Four Python projects that take a dataset from exploratory profiling to validation and feature preparation. All sample data is synthetic. Python 3.10+ is required, with no third-party dependencies.

| Day | Project | Practice | Workbook |
| --- | --- | --- | --- |
| 1 | [AI Dataset Inspector](docs/01-dataset-inspector/README.md) | Profile a CSV and quantify target imbalance | [Day 1 workbook](docs/01-dataset-inspector/WORKBOOK.md) |
| 2 | [Dataset Validation Engine](docs/02-validation/README.md) | Enforce a JSON data contract and report every violation | [Day 2 workbook](docs/02-validation/WORKBOOK.md) |
| 3 | [Mathematical Operations Library](docs/03-math/README.md) | Implement statistics, scaling, distances, and similarity | [Day 3 workbook](docs/03-math/WORKBOOK.md) |
| 4 | [Similarity Search Engine](docs/04-similarity-search/README.md) | Rank vectors by cosine similarity or Euclidean distance | [Day 4 workbook](docs/04-similarity-search/WORKBOOK.md) |

Each day includes a chart generated from the project examples, a Mermaid diagram, and guides for theory, research, implementation, testing, common mistakes, and daily assessment. Exercises, explained solutions, interview questions, and workbooks are linked from each daily README.

[Project progress](PROGRESS.md) · [Skill matrix](SKILL_MATRIX.md)

```bash
python3 -m ai_engineering inspect examples/customers.csv --target churn
python3 -m ai_engineering validate examples/customers.csv examples/customers.schema.json
python3 -m ai_engineering math 1 2 3
python3 -m ai_engineering search examples/vectors.csv 1 0 --k 2
python3 -m examples.similarity_search_demo
python3 -m unittest discover -s tests -v
```

The CLI writes JSON to stdout. Exit code `0` means success, `1` means a readable dataset failed validation, and `2` means the command could not complete. Error diagnostics go to stderr. GitHub Actions runs the same test suite against Python 3.10, 3.12, and 3.14 on pushes and pull requests.
