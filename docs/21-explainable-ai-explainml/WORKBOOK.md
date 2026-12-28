# ExplainML workbook

## Theory and implementation

The [engine](../../src/explainml/studio.py) trains preprocessing and a model on one partition. Permutation importance measures what happens to a holdout score when original input values are shuffled. SHAP decomposes a prediction relative to a reference background. ICE traces one row as an input changes, and PDP averages the traces.

## Exercises and worked solutions

1. **Why might correlated features show low permutation importance?** Either feature can replace information carried by the other.
2. **What should SHAP contributions sum to?** The prediction minus the model's expected output for the explanation background.
3. **What does PDP hide?** Different row-level responses can average to a flat curve. Compare ICE traces.
4. **Does a within-range what-if reveal a causal effect?** It describes how the fitted model responds to an input scenario. A causal claim needs evidence beyond the fitted model.

## Interview and assessment

Explain one holdout row, compare the local and global rankings, then change one feature within the allowed domain. Reconcile the new model output with the original explanation and record a limitation in the model card.

**CV bullet** — Built a local model interpretability studio with SHAP, held-out permutation importance, PDP/ICE, constrained scenarios, and model cards.
