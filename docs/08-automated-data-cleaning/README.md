# Day 08 · DataPolish

DataPolish is a local Streamlit workspace that profiles CSV and XLSX files, previews user-selected cleaning rules, and exports a new CSV.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-datapolish.txt
python -m streamlit run apps/datapolish/app.py
python -m pytest tests/datapolish -q
```

Use the included 1,000-row synthetic customer dataset or upload up to 5 MB. XLSX reads the first sheet. Choose numeric conversion for `age` and `income`, ISO date conversion for `signup_date`, text normalization for `segment`, and median imputation for income. Review the before-and-after chart and change log before downloading.

![Observed sample results before and after cleaning](results.svg)

This example applies segment normalization, numeric income conversion with median fill, ISO date conversion, and deduplication. Invalid dates become missing, so the missing count can increase even as the number of invalid formats falls.

```mermaid
flowchart LR
    Upload["CSV or XLSX"] --> Profile["Profile original"]
    Profile --> Rules["Choose rules"]
    Rules --> Preview["Review changes"]
    Preview --> Export["Download CSV"]
```

| View | What to inspect |
| --- | --- |
| Original | 1,000 synthetic records and 20 exact duplicate rows |
| Cleaning rules | Missing values, duplicates, types, text, and outliers |
| Preview | Quality metrics, resulting rows, and an operation-count audit |

The rule-based advisor runs locally. It makes suggestions based on issue counts. The quality score averages completeness, row uniqueness, and validity under the selected conversions. Potential outliers are reported separately. This is an exploratory cleaning tool. Fit imputation and outlier thresholds on training data only when using these ideas in an ML workflow.

[Architecture](ARCHITECTURE.md) · [Research](RESEARCH.md) · [Exercises](EXERCISES.md) · [Testing](TESTING.md) · [Workbook](WORKBOOK.md)

[Interview questions](INTERVIEW.md) · [Daily assessment](DAILY_ASSESSMENT.md)
