# Day 18 · TuneLab

Compare grid search, random search, and Optuna TPE on identical training folds. TuneLab is a local Streamlit workspace with SQLite checkpoints, validation curves, and a final holdout report for the selected configuration.

## Demo

![TuneLab replays a checkpoint, three completed searches, and final holdout evaluation](demo.gif)

The GIF replays a real run on the bundled synthetic churn data. It shows 12 attempts saved before resuming, 30 attempts per strategy after completion, and evaluation of the validation winner on 200 holdout rows. [Recorded scores and timings](DEMO_RESULTS.md)

## What I built

- Search spaces for logistic regression and random forest, with a default-estimator baseline.
- Grid, seeded random search without replacement, and Optuna TPE with optional median pruning.
- A durable registry that records each attempted configuration, fold scores, elapsed time, failures, and pruning.
- A resume check that matches the dataset fingerprint, configuration, protocol version, and package versions.
- A dashboard for trial progress, score versus runtime, search settings, optional Optuna fANOVA importance, and report exports.

## What changed from Day 17

| Day 17 · FeatureForge | Day 18 · TuneLab |
| --- | --- |
| Compare different feature sets with one classifier. | Compare different hyperparameter configurations for the selected estimator. |
| Summarize performance across shared folds. | Track every trial and compare search progress against time and budget. |
| Export the winning feature pipeline's results. | Persist partial studies and resume a compatible experiment. |

## Run the project

From the repository root with Python 3.12:

```bash
python3 -m venv .venv-tunelab
source .venv-tunelab/bin/activate
python -m pip install -r requirements-tunelab.txt
python -m streamlit run apps/tunelab/app.py
```

1. Use the bundled churn data or upload a UTF-8 CSV up to 5 MB. Select the target and positive label.
2. For the recorded demo, choose **Logistic regression**, five folds, 30 attempts, and leave pruning off.
3. Set **Maximum new trials this run** to 12 and click **Run or resume**. Then select the saved study and resume with a higher limit. For a quick run, set the budget to 3 before starting.
4. Compare the best-so-far scores, trial durations, and baseline. Download the JSON report or CSV trial history.

The app uses `tunelab.sqlite3` in the working directory. Set `TUNELAB_DB` to choose a different local file. Re-upload the original dataset when resuming a CSV-backed experiment. The registry stores the dataset fingerprint and trial outcomes.

## Evaluation workflow

```mermaid
flowchart LR
    Data["Binary dataset"] --> Split["Stratified split"]
    Split --> Search["Search on shared training folds"]
    Search --> Store["Checkpoint trials in SQLite"]
    Store --> Final["Refit winner and score holdout"]
    Split --> Final
```

The same attempt budget applies to all three strategies. Pruned and failed attempts count against it. TPE may revisit a configuration. A holdout report is available after all strategies exhaust their budgets and at least one trial completes successfully. [Architecture and resume protocol](ARCHITECTURE.md)

## Test the project

```bash
python -m pytest tests/tunelab -q
```

The tests exercise configuration and dataset validation, candidate reproducibility, SQLite checkpoints, resume mismatches, trial failures, split boundaries, and the Streamlit flow.

## What I would improve next

| Improvement | How I would measure it |
| --- | --- |
| Compare strategies across several datasets and random seeds. | Report score and runtime distributions against the default baseline. |
| Add grouped and chronological splits. | Verify that entities and future rows cannot cross the evaluation boundary. |
| Move long searches to a background worker. | Measure UI responsiveness and test recovery after an interrupted process. |
| Compare fixed wall-clock budgets alongside trial budgets. | Plot quality against elapsed time and show how pruning changes compute spent. |

[Theory, exercises, worked solutions, and interview practice](WORKBOOK.md)
