# Testing

```bash
python -m pytest tests/modelbench -q
```

The suite checks malformed input, unusable labels and split settings, numerical and categorical preprocessing, all four model pipelines, winner selection, threshold tuning, holdout counts, reproducibility, exports, and a Streamlit interaction. Use the root GitHub Actions workflow to verify the integrated suite.

Local verification passed all 34 cases on Python 3.12, including the dashboard interaction and the check that only the winner sees holdout rows.
