# AnomalyWatch workbook

## Theory and implementation

The [engine](../../src/anomalywatch/studio.py) learns a training reference and assigns a continuous score to unseen rows. Z-score uses standard deviation. MAD uses median absolute deviation. IQR measures excursions beyond the central quartiles. Isolation Forest, novelty LOF, and One-Class SVM use different definitions of unusual behavior.

## Exercises and worked solutions

1. **Why fit scaling before looking at validation and test rows?** Fitting to later records lets future distribution changes alter the historical reference.
2. **Why can the test alert rate exceed the validation target?** The cutoff is fixed, and the distribution of later scores may shift.
3. **Why is ROC-AUC unavailable when every test row is normal?** There are no positive examples to compare with negatives.
4. **Why use LOF in novelty mode?** The workflow needs scores for unseen validation and test records.

## Interview and assessment

Compare MAD with Isolation Forest on the labeled demo. Then hide labels and explain which comparisons remain possible. Change the alert budget and document its effect on the review queue.

**CV bullet** — Built a chronological anomaly detection workspace with six detectors, validation-only threshold calibration, and reproducible holdout reports.
