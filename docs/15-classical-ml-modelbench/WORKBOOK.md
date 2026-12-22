# Day 15 workbook

Spend 4–5 hours reproducing the experiment and explaining the selection protocol. Start with the demo, then try a small binary CSV with mixed types.

1. Run a dummy baseline and logistic regression, then add both tree models.
2. Exclude a suspected identifier. Compare cross-validation before and after, and explain why changing a plan after seeing holdout scores limits the interpretation of later holdout results.
3. Select the positive class and explain which error is a false negative for it.
4. Export a report and record the seed, fingerprint, metric, threshold, and package versions.

**Acceptance check** — Every preprocessing fit uses only its fold's training rows. Model selection uses mean validation F1. Threshold selection uses training out-of-fold predictions. Only the selected model receives a holdout report.

**CV bullet** — Built a Streamlit classification benchmark with fold-local preprocessing, stratified cross-validation, holdout evaluation, and reproducible experiment exports.
