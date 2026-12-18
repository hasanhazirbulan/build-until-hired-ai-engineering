# Day 2 · Dataset Validation Engine

[Daily workbook](WORKBOOK.md)

Turn observations from Day 1 into a repeatable data contract. Budget 4–5 hours. Start with schema and column checks, implement the row checks, then verify error reports and CLI exit codes.

```mermaid
flowchart TD
    Schema["JSON contract"] --> Check["Check rule definitions"]
    CSV["CSV file"] --> Header["Compare headers"]
    Check --> Header
    Header --> Cells["Parse cells and apply rules"]
    Cells --> Report["Structured validation report"]
```

## Project retrospective

**Problem.** A one-time data audit cannot stop invalid records from returning in later datasets.

**Engineering decision & trade-off.** Enforce a typed JSON contract and collect meaningful errors across records. Skip dependent checks after a parse failure to avoid misleading diagnostics.

**What changed / evidence.** The invalid fixture reports nine issues and exits 1; the valid fixture exits 0. Typed IDs detect the 01/1 collision.

**What I would do differently today.** Add versioned contracts, cross-field checks and severity levels; test malformed inputs with generated fixtures and measure error-report usefulness.


## Run the project

```bash
python3 -m ai_engineering validate examples/customers.csv examples/customers.schema.json
python3 -m ai_engineering validate examples/customers-invalid.csv examples/customers.schema.json
```

The valid example exits 0. The invalid example returns nine issues and exits 1. The ID `01` in data row 2 collides with the ID `1` in data row 1 because the engine converts both to integers. The `age` value `nope` triggers a type issue. Comparing it with the minimum would produce a second, misleading issue, so the engine skips subsequent rules for that cell.

## Contract reference

| Rule | Behavior |
| --- | --- |
| `type` | Required. One of `string`, `integer`, `number`, or `boolean` |
| `required` | Requires the header and a nonempty value in every data record |
| `unique` | Reports each repeated typed value after its first occurrence |
| `min`, `max` | Inclusive bounds for numeric columns |
| `allowed` | Nonempty list of allowed typed values |
| `allow_extra` | Top-level option that permits undeclared headers when true |

Optional blank cells skip the value checks. Header issues have `row: null`. Cell issues use the 1-based data record number. A quoted value can span physical lines, so the record number can differ from the line number. Structural CSV errors and invalid schema definitions exit 2. See [the validator](../../ai_engineering/validation.py) and the [example contract](../../examples/customers.schema.json).

## Check your work

Enable `allow_extra`, add a new header with one value per row, and rerun validation. Check that invalid values in existing columns still produce issues. Continue with [exercises](EXERCISES.md), [explained solutions](SOLUTIONS.md), and [interview questions](INTERVIEW.md). Day 3 applies [feature transformations](../03-math/README.md) to validated numeric columns.

## Worked example in the chart

![Counts of contract issues by validation rule](images/validation-errors.svg)

The invalid sample produces nine issues. Repeated IDs, blank required labels, and negative incomes each contribute multiple issues.

## Study guides

- [Theory](THEORY.md)
- [Research questions and references](RESEARCH.md)
- [Architecture](ARCHITECTURE.md)
- [Implementation walkthrough](IMPLEMENTATION.md)
- [Testing guide](TESTING.md)
- [Common mistakes](COMMON_MISTAKES.md)
- [Daily assessment](DAILY_ASSESSMENT.md)
