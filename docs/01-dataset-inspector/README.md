# Day 1 · AI Dataset Inspector

[Daily workbook](WORKBOOK.md)

Estimate the quality and shape of a CSV before writing model code. Budget 3–4 hours. Spend the first hour on parsing and profiling, the second on the CLI and tests, and the remainder on the exercises.

```mermaid
flowchart LR
    CSV["CSV file"] --> Parse["Parse headers and rows"]
    Parse --> Profile["Compute column profiles"]
    Parse --> Target["Count target labels"]
    Profile --> Report["JSON report"]
    Target --> Report
```

## Project retrospective

**Problem.** A training dataset can conceal missing values and class imbalance before modeling begins.

**Engineering decision & trade-off.** Profile normalized CSV strings and infer basic types without adding dependencies. Retain full rows for a small teaching dataset, trading memory use for simplicity.

**What changed / evidence.** The four-row fixture reveals one missing income and a 3:1 target split; a majority predictor would achieve 75% accuracy on this sample.

**What I would do differently today.** Stream rows for large files, define nullable types explicitly, and record profiling reports as baseline artifacts before comparing quality across datasets.


## Run the project

```bash
python3 -m ai_engineering inspect examples/customers.csv --target churn
```

The report shows four rows, four columns, and zero duplicate rows. The `income` column has one missing value and three distinct observed values. The `churn` labels are three `no` and one `yes`, so a classifier that always predicts `no` would score 75% accuracy on this sample. This illustrates why minority-class recall matters.

## Walk through the code

- [The CSV loader](../../ai_engineering/dataset.py) consumes the file with Python's CSV parser, which preserves separators inside quoted cells. It strips surrounding whitespace and accepts UTF-8 with or without a byte-order mark. It rejects duplicate or empty headers and rows with an unexpected number of cells.
- [The inspector](../../ai_engineering/inspector.py) tries boolean, integer, and finite number conversion in that order on observed values. All-empty columns are `unknown`. Numeric columns include minimum and maximum. Unique values and duplicate rows are counted using normalized strings, so `01` and `1` remain distinct during profiling.
- The target fraction divides a class count by the number of observed target labels. The report separately counts missing labels. A target with no observed labels produces an empty class map.

The teaching implementation retains rows in memory. For a large file, accumulate running counts and extrema as rows arrive. Exact uniqueness still requires storage proportional to the number of distinct values.

## Check your work

Run the CLI with an absent target and confirm it returns exit code 2. Inspect the invalid fixture and find the one duplicated row. Continue with [exercises](EXERCISES.md), [explained solutions](SOLUTIONS.md), and [interview questions](INTERVIEW.md). The next project turns these exploratory observations into [explicit validation rules](../02-validation/README.md).

## Worked example in the chart

![Missing cells by column and observed churn counts](images/dataset-profile.svg)

Income is missing in 1 of 4 records. The majority label represents 3 of 4 observed labels, giving a 75% majority baseline on this fixture.

## Study guides

- [Theory](THEORY.md)
- [Research questions and references](RESEARCH.md)
- [Architecture](ARCHITECTURE.md)
- [Implementation walkthrough](IMPLEMENTATION.md)
- [Testing guide](TESTING.md)
- [Common mistakes](COMMON_MISTAKES.md)
- [Daily assessment](DAILY_ASSESSMENT.md)
