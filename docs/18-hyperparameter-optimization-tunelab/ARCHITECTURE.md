# Architecture

- [Optimizer](../../ai_engineering/tunelab/optimizer.py) creates the stratified train and holdout partitions before it evaluates candidates. Each fold fits a fresh ModelBench preprocessing pipeline using only its training rows.
- SQLite stores the experiment manifest and one row per completed, failed, or pruned attempt. Resume reconstructs the Optuna study from persisted trials and derives the next sampler seed from the trial number. It resumes between trials, so an interrupted in-flight trial can be rerun.
- The grid walks a fixed product ordering. Random search permutes that same finite grid without replacement, and TPE proposes settings conditioned on recorded outcomes. The optional median pruner applies to TPE.
- The final report ranks candidates by validation F1, refits the winner on training rows, and scores holdout. The UI caches its latest report in session state and persists the study across sessions using SQLite.

Use one writer per study for timing comparisons. Multiple simultaneous runs can duplicate work even though SQLite prevents duplicate trial records. The split assumes independent rows, and repeated holdout review can bias later configuration decisions.
