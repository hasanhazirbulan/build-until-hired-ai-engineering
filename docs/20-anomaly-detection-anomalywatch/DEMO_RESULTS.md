# Recorded demo

The seeded sensor fixture contains 1,000 rows. Thresholds target 5% alerts on the 200-row validation block. All scores below describe the final 200 rows.

| Detector | Alerts | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| Z-score | 3 | 1.000 | 0.333 | 0.500 |
| IQR | 4 | 1.000 | 0.444 | 0.615 |
| MAD | 4 | 1.000 | 0.444 | 0.615 |
| Isolation Forest | 0 | 0.000 | 0.000 | 0.000 |
| Local Outlier Factor | 3 | 1.000 | 0.333 | 0.500 |
| One-Class SVM | 3 | 1.000 | 0.333 | 0.500 |

Isolation Forest produced zero holdout alerts at this validation-calibrated cutoff. IQR and MAD each flagged four events with a holdout F1 of 0.615. Treat those outcomes as observations for this fixture and operating point.
