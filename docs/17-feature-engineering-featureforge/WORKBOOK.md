# FeatureForge workbook

## Theory and architecture

Engineering creates a new representation from existing inputs. Selection keeps some of the resulting dimensions. Variance removes constants, correlation removes near-duplicate linear signals, mutual information ranks association with the target, and L1 shrinkage can drive some weights to zero.

Trace the [pipeline](../../src/featureforge/studio.py) from its shared stratified folds to preprocessing and model selection. Fitting a target-aware selector against the full dataset before cross-validation would make the validation estimate optimistic.

## Exercises with solutions

1. **What happens to spend divided by zero visits?** The ratio becomes missing and the pipeline learns an imputation value from the fold's training rows.
2. **Why can a recipe improve a linear classifier?** Ratios and interactions expose nonlinear relationships in the original inputs as explicit model inputs.
3. **Why did the engineered pipeline win the reported tie?** Candidate order is fixed and the first maximum is kept. The holdout doesn't resolve ties.
4. **Why inspect both a correlation heatmap and missingness?** Correlation reveals relationships among observed values. Missingness shows whether two features are available for the same rows.

## Interview and assessment

Explain how you would test for target leakage through an identifier or a post-conversion field. Reproduce the demo, switch selectors, and export the change in validation F1 relative to raw inputs.

**CV bullet** — Built fold-local feature engineering and selection pipelines with paired validation, model-input lineage, and reproducible holdout reporting.
