# Interview and daily assessment

| Question | What to explain |
| --- | --- |
| How did you prevent preprocessing leakage? | Each fold gets a fresh pipeline fitted only on its own training rows. |
| How did you choose a model and threshold? | Model by mean validation F1 at 0.5. Threshold by pooled out-of-fold F1 for the winner. |
| Why can a high ROC-AUC coexist with low recall? | Ranking quality and decisions at one threshold measure different things. |
| What risks remain in a CSV workflow? | Temporal and entity leakage, labels encoded in features, and repeated reuse of the same holdout. |

Run the same configuration twice and compare the fingerprint, winning model, and scores. Durations can change. Then swap the positive label and explain how false positives and false negatives change meaning.
