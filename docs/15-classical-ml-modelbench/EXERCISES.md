# Exercises and worked solutions

1. **Predict what happens for an always-negative model when 99 of 100 labels are negative.** Accuracy is 0.99. Positive recall and F1 are zero.
2. **Why use identical folds?** The candidate scores share the same data splits, reducing differences caused purely by different fold composition.
3. **Why avoid tuning the threshold on holdout?** The resulting metrics would evaluate a decision rule already selected using the holdout labels.
4. **What happens when a categorical feature contains an unseen value?** The fitted encoder ignores the unseen category and produces zeros for that feature's encoded categories.
5. **How would you test leakage from duplicate users?** Split on customer identifiers so records from the same customer stay in one partition, then compare with stratified row splits.
