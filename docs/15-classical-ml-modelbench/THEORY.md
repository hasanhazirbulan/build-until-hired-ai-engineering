# Theory and research

Logistic regression models log-odds through a linear score. A decision tree picks boundaries that reduce impurity. A random forest aggregates randomized trees to reduce the instability of individual trees. A dummy classifier provides a reference for interpreting accuracy under class imbalance.

A classification threshold maps each probability to a label. Precision is TP / (TP + FP). Recall is TP / (TP + FN). F1 is the harmonic mean of those two measures. ROC-AUC evaluates ranking over many thresholds, while a confusion matrix describes errors at one threshold.

- Explain why imputation and category learning belong inside a cross-validation pipeline.
- Compare fold-average F1 with a single F1 computed from pooled out-of-fold predictions.
- Explain why random stratification can be unsuitable for grouped customers or time-ordered events.

[scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) · [Cross-validation guide](https://scikit-learn.org/stable/modules/cross_validation.html) · [Decision thresholds](https://scikit-learn.org/stable/modules/classification_threshold.html)
