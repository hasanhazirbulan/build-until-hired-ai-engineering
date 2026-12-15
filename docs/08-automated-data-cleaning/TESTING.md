# Testing

Run `python -m pytest tests/datapolish -q` after installing the Day 08 requirements. Cases cover upload size and type, XLSX parsing, leading-zero identifiers, five imputation policies, both outlier methods, nonmutation, idempotency, bad dates, reporting versus deletion, score and advisor output, and the demo dataset size. The existing unittest and API jobs remain in the repository workflow.

For a manual UI check, open the Streamlit app, choose the synthetic dataset, convert income to numeric, and select median imputation. Compare the before-and-after metrics, check the audit, download the CSV, then reload the source to confirm it still has 1,000 rows.

Local verification passed 20 Day 08 pytest cases, including the Streamlit app test, plus 32 legacy unittest cases.
