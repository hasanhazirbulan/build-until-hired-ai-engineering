# Recorded demo

Seed 42, five stratified folds, logistic regression, no pruning, and 30 attempts per strategy. The run saved 12 trials before resuming. Times sum trial durations and vary by machine.

| Strategy | Attempts | Best validation F1 | Trial time |
| --- | ---: | ---: | ---: |
| Grid | 30 | 0.895 | 1.39 s |
| Random | 30 | 0.895 | 1.44 s |
| Optuna TPE | 30 | 0.895 | 1.45 s |

Default baseline CV F1 was **0.885**. The selected **Grid** configuration achieved **0.862 holdout F1** and **0.960 holdout ROC-AUC** on 200 rows.

The three strategies tied on this run. Grid appears first in the fixed tie order, so its configuration received the holdout evaluation.
