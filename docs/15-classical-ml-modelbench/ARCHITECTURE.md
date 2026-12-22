# Architecture

The [experiment module](../../src/modelbench/experiment.py) validates the CSV and label, then creates deterministic stratified indices. The training partition supplies one set of fold indices shared across models. On each fold a new pipeline learns numerical imputation and scaling, categorical missing-value handling and one-hot encoding, and the classifier. Fold predictions are placed back in their original training positions.

The winning model comes from mean fold F1 at threshold 0.5. Its threshold is tuned using training out-of-fold predictions. The winner is refit on the training partition and evaluated on the held-out rows. The report combines phase-specific metrics with a source fingerprint, seed, package versions, and wall-clock durations. The [Streamlit app](../../apps/modelbench/app.py) keeps the last ten reports in session memory.
