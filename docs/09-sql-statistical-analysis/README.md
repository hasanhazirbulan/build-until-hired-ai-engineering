# Day 09 · InsightLab

InsightLab is a local sales dashboard that combines SQLite analysis, descriptive statistics, and a conversion A/B test. Its reproducible synthetic dataset has 200 customers, 50 products, 1,000 orders, and 2,500 line items. The seed is 42.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-insightlab.txt
python -m streamlit run apps/insightlab/app.py
python -m pytest tests/test_statistical_analysis.py -q
```

| View | What to try |
| --- | --- |
| Sales | Switch from 2025 to 2024. The monthly chart retains 12 months and shows zero revenue in 2024. |
| Statistics | Compare Pearson and Spearman for units versus order value. Review the descriptive summary and regional Welch test. |
| Conversion A/B test | Change the variant from 130 to 140 conversions out of 1,000 and see how lift and the two-sided p-value change. |
| Exports | Download all report sections as JSON or the selected year's monthly sales as CSV. |

Monthly sales and its CSV export follow the selected year. Category revenue, top customers, and statistical summaries use the full fixture. Revenue is calculated from quantity and the recorded order-time price, both stored as integers. The dashboard charts convert cents to currency units, and exports preserve cents.

[Architecture](ARCHITECTURE.md) · [Implementation](IMPLEMENTATION.md) · [Theory](THEORY.md) · [Research](RESEARCH.md) · [Testing](TESTING.md)

[Workbook](WORKBOOK.md) · [Exercises](EXERCISES.md) · [Solutions](SOLUTIONS.md) · [Interview](INTERVIEW.md) · [Common mistakes](COMMON_MISTAKES.md) · [Daily assessment](DAILY_ASSESSMENT.md)
