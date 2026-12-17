# Testing

```bash
python -m pytest tests/test_statistical_analysis.py -q
```

The suite covers fixture sizes and determinism, foreign keys, rollback, monetary constraints, bound filters, sparse months, ties, statistical edge cases, JSON and CSV export, and changing the selected year in Streamlit.

Local verification passed 27 Day 09 cases and 20 Day 08 cases. Unittest discovery passed 59 cases in the environment with the statistical dependencies installed.
