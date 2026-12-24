# PriceLens workbook

## Theory and architecture

MAE describes average absolute error in the target's units. RMSE penalizes large errors more heavily. A split-conformal radius comes from the ceiling of `(n + 1) × coverage` applied as a one-based rank in sorted absolute residuals. The calibration observations must be separate from the examples that trained and selected the model.

Trace a CSV through the [regression pipeline](../../src/pricelens/studio.py). Training folds fit the imputers, encoder, scaler, and regressor. The calibration split determines the radius, and the holdout measures it once.

## Exercises with solutions

1. **Find the radius for residuals 1, 2, 3, 4 at 50% coverage.** The rank is ceil(5 × 0.50) = 3, so the radius is 3.
2. **What does a positive residual mean?** The true price exceeds the prediction, since residual equals actual minus predicted.
3. **Why can the observed holdout coverage differ from 90%?** The holdout is a finite sample, and the conformal statement concerns marginal behavior under exchangeability.
4. **What happens if a prediction has a district unseen during training?** The encoder ignores the new category and maps its indicator group to zeros.

## Interview and assessment

Explain why a calibration set cannot also be used to choose the regressor. Export a demo report, identify its three split sizes, and reproduce the coverage fraction by counting covered rows in the prediction CSV.

**CV bullet** — Built a six-model regression benchmark with cross-validated selection, split-conformal calibration, residual analysis, and batch inference.
