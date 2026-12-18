# Day 09 · InsightLab

Explore monthly sales, compare statistical measures, and evaluate a conversion A/B test in a local Streamlit dashboard. The reproducible SQLite dataset contains 200 customers, 50 products, 1,000 orders, and 2,500 line items generated with seed 42.

## Project retrospective

**Problem.** A dashboard can show trends without making the assumptions behind statistical conclusions visible.

**Engineering decision & trade-off.** Use integer cents for revenue reconciliation, parameterized SQLite queries and separate descriptive statistics and A/B analysis.

**What changed / evidence.** The seeded orders total 1,077,116.19 units in 2025; August leads with 118,884.33 across 113 orders. The README documents 27 test cases. All figures are synthetic.

**What I would do differently today.** Add confidence intervals, effect sizes and experiment power; clearly align date filters across views and validate with an independent real dataset.


## Run the project

Run these commands from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-insightlab.txt
python -m streamlit run apps/insightlab/app.py
```

## Worked example

![Bar chart of synthetic 2025 monthly revenue, with August as the highest month](monthly-revenue.svg)

The seeded 2025 orders total **1,077,116.19 currency units**. August is the highest month at **118,884.33** across **113 orders**. Switch the dashboard to 2024 to see how it displays a complete 12-month series when there are no orders.

| View | What to try |
| --- | --- |
| Sales | Compare monthly and category revenue, inspect the top five customers, and find customers without orders. |
| Statistics | Compare Pearson and Spearman for units versus order value. Review order-value summaries and the regional Welch test. |
| Conversion A/B test | Keep the control at 100 conversions out of 1,000. Change the variant from 130 to 140 out of 1,000 and compare lift and the two-sided p-value. |
| Exports | Download the sales and statistics report as JSON or the selected year's monthly sales as CSV. |

The selected year controls monthly sales and its CSV export. Category totals, customer rankings, and descriptive statistics use the full fixture. SQLite computes revenue from quantities and order-time prices in integer cents. The charts display currency units, and exports retain cents.

## Architecture

```mermaid
flowchart LR
    Seed["Synthetic sales data"] --> Load["Transactional load"]
    Load --> SQL["Read-only SQLite"]
    SQL --> Analysis["SQL and SciPy analysis"]
    Analysis --> UI["Dashboard and exports"]
```

See the [architecture](ARCHITECTURE.md) and [implementation walkthrough](IMPLEMENTATION.md) for the relational schema, rollback behavior, and parameterized queries.

## Test the project

```bash
python -m pytest tests/test_statistical_analysis.py -q
```

The 27 Day 09 cases cover relational constraints, rollback, revenue reconciliation, statistical edge cases, exports, and the dashboard year filter. [Testing guide](TESTING.md)

## Study path

| Stage | Materials |
| --- | --- |
| Learn | [Workbook](WORKBOOK.md) · [Theory](THEORY.md) · [Research](RESEARCH.md) |
| Practice | [Exercises](EXERCISES.md) · [Worked solutions](SOLUTIONS.md) · [Common mistakes](COMMON_MISTAKES.md) |
| Review | [Interview questions](INTERVIEW.md) · [Daily assessment](DAILY_ASSESSMENT.md) |
