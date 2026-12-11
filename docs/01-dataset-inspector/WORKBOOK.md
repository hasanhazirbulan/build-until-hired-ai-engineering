# Day 1 workbook · AI Dataset Inspector

## Objective and timebox

In 3–4 hours, build a command-line tool that summarizes an unfamiliar CSV before you use it for training. This is the starting point for the program. Keep the column names, missing-value conventions, and observed target labels for the contract you will write on Day 2.

## Research questions

1. How does a CSV parser distinguish a literal comma from a field separator? Predict what happens with a quoted, multiline field and verify it with a fixture. [Python CSV documentation](https://docs.python.org/3/library/csv.html)
2. When should a digit-only column be interpreted as a string? Compare a postal code, a year, and a customer ID. Explain the impact of dropping leading zeros.
3. Which quantities can you compute in one pass with constant working memory per column? Compare the maximum, exact uniqueness, and class counts. [Python collections documentation](https://docs.python.org/3/library/collections.html)
4. How should command output support both a human and a script? Compare a successful JSON report with invalid-input diagnostics on stderr. [Python argparse documentation](https://docs.python.org/3/library/argparse.html)

## Implementation milestones

| Time | Build and verify |
| --- | --- |
| 45 min | Read a CSV with the standard parser. Verify quoted delimiters, trimmed headers, and useful errors for inconsistent rows. |
| 60 min | Calculate missing counts, inferred types, distinct counts, numeric extrema, and duplicate records. Compare the results with a manually counted fixture. |
| 45 min | Add target profiling and JSON output. Try a missing target header and a target column without observed labels. |
| 30–90 min | Run the tests, work the exercises, and rehearse the project explanation. |

Use the [architecture diagram and walkthrough](README.md), then work through the [exercises](EXERCISES.md), [explained solutions](SOLUTIONS.md), and [interview questions](INTERVIEW.md).

## MVP acceptance criteria

- [ ] The sample command reports 4 records, 4 columns, 0 duplicate records, and 1 missing income value.
- [ ] Target values `yes` and `no` have fractions 0.25 and 0.75. A target with zero observed values returns an empty class map.
- [ ] The invalid fixture reports 1 repeated record. Values written as `1` and `01` remain distinct for raw counts.
- [ ] An invalid header, ragged row, or unknown target fails with a diagnostic and exit code 2.
- [ ] The usage example and tests run from the repository root.

```bash
python3 -m ai_engineering inspect examples/customers.csv --target churn
python3 -m ai_engineering inspect examples/customers-invalid.csv
python3 -m unittest discover -s tests -v
```

## Portfolio and interview output

Keep the README command reproducible. Save one sample report locally and practice explaining its most important signal in 30 seconds.

**CV bullet:** Built a Python CLI that profiles CSV datasets and reports missing values, duplicate records, and class distributions as structured JSON.

**Interview talking point:** Explain why target fractions use the number of observed labels and show how missing labels are reported separately. Discuss the cost of exact uniqueness as the dataset grows.

## Stretch goals

- Add a streaming summary and compare peak memory against the current implementation on 10,000 and 100,000 synthetic rows.
- Add a date-like column detector using explicit formats. Test ambiguous dates, invalid leap days, and ID strings.

## Reflection

- Which statistic exposed the most important issue in the sample, and what action follows from it?
- Where would the tool make a wrong inference on a real dataset?
- Which observed properties should become required constraints on Day 2?
