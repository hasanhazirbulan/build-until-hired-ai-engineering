# Architecture and implementation

The [Streamlit app](../../apps/datapolish/app.py) collects choices into a Rules object. The [pipeline](../../src/data_cleaning/pipeline.py) loads data, profiles the original, copies it, then runs normalization, type conversion, missing-value handling, duplicate removal, and optional outlier removal. The audit captures operation counts. The frontend renders the resulting profile and offers a CSV download.

```mermaid
flowchart TD
    Upload["Bounded upload"] --> Input["Parse as text"]
    Input --> Metrics["Original quality metrics"]
    Input --> Clean["Apply rules to a copy"]
    Clean --> Audit["Cleaned preview and audit"]
    Metrics --> Audit
    Audit --> CSV["CSV export"]
```

The engine checks for a fixed point and rejects rules that exceed its pass limit. Removing outliers can cause another pass to recompute thresholds on remaining rows. Review the audit before exporting when using outlier removal. Run it in report mode to preserve flagged rows.

The implementation uses vectorized Pandas and NumPy operations and keeps the source data in memory for comparison.
