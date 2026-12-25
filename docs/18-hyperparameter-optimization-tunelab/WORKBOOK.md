# TuneLab workbook

## Theory

Grid search follows a predefined order. Random search uses a seeded permutation of the same choices. TPE uses previous trial scores to guide the next choice. Pruning stops unpromising trials after partial fold results, which can reduce compute for the same number of attempts.

## Exercises and worked solutions

1. **Why share the folds?** Scores become paired comparisons on the same validation examples. Differences in fold composition would otherwise add noise.
2. **Does the same trial limit guarantee the same cost?** Depth, tree count, and early stopping change the cost of a trial. Compare elapsed time and completed folds as well as attempts.
3. **What should make resume fail?** A changed file, target, seed, search budget, or dependency version changes the study manifest. Continuing under the old ID would mix comparisons.
4. **When is TPE importance unreliable?** A small, narrow, or nearly constant search trace gives weak evidence about which parameters drive performance.
5. **Why is the holdout idle before completion?** Ranking candidates or adapting settings with holdout scores would use the final test set as another validation set.

## Interview practice

Explain the difference between a learned model parameter and a hyperparameter. Resume the bundled demo after three attempts, describe how the completed folds survive a restart, and compare the winning validation score with both the baseline and the final holdout score.

**CV bullet** — Built a resumable hyperparameter search studio with shared stratified folds, Optuna TPE, SQLite trial history, and isolated holdout evaluation.
