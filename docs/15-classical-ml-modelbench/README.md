# Day 15 · ModelBench

Train and compare binary classifiers from a CSV, then inspect the selected model on a held-out split. ModelBench is a local Streamlit app with a reproducible 1,000-row synthetic churn demo.

## Demo

![ModelBench replays a real synthetic churn experiment, including the split, cross-validation leaderboard, and winner's holdout metrics](demo.gif)

The GIF replays the default experiment with an 80/20 split, five stratified folds, and seed 42. The leaderboard uses average validation scores. The final frame shows holdout metrics for the selected model.

In this run, **Random forest** led mean validation F1 at **0.908**. At the out-of-fold threshold of **0.40**, its 200-row holdout scored **0.909 F1** and **0.987 ROC-AUC**. The demo used scikit-learn 1.10.0.

## What I built

- A CSV workspace with positive-label selection, feature exclusion, and an experiment history.
- A shared evaluation protocol for dummy, logistic regression, decision tree, and random forest classifiers.
- Fold-local preprocessing for missing values, numeric scaling, and categorical encoding.
- A model leaderboard, a held-out ROC curve and confusion matrix, and a threshold curve computed from out-of-fold probabilities.
- JSON and CSV reports with scores, durations, and reproducibility details in the JSON metadata.

## What changed from Day 14

| Day 14 · ProofLab | Day 15 · ModelBench |
| --- | --- |
| Checks candidate LLM behavior against benchmark cases. | Trains and compares classical classifiers on labeled rows. |
| Applies release gates to recorded evaluation results. | Selects a candidate on validation and reports its performance on an isolated holdout. |
| Tracks benchmark evidence and regressions. | Exports dataset fingerprints, split settings, model scores, and selected thresholds. |

## Run the project

From the repository root, use Python 3.12.

```bash
python3 -m venv .venv-modelbench
source .venv-modelbench/bin/activate
python -m pip install -r requirements-modelbench.txt
python -m streamlit run apps/modelbench/app.py
```

1. Click **Run experiment** for the synthetic churn demo.
2. Open **Model comparison** to compare mean fold scores and F1 variability.
3. Inspect **Winner holdout** for the confusion matrix and ROC curve.
4. Open **Threshold analysis** to see the precision and recall trade-off on training out-of-fold predictions.
5. Try a UTF-8 CSV up to 5 MB. Select its binary target, positive label, and features to exclude.

## Evaluation workflow

```mermaid
flowchart LR
    CSV["CSV or demo data"] --> Split["Stratified train and holdout"]
    Split --> CV["Training folds fit pipelines"]
    CV --> Select["Select model and OOF threshold"]
    Select --> Evaluate["Evaluate winner on holdout"]
    Split --> Evaluate
```

Candidate models share the same stratified folds and are ranked by mean validation F1 at 0.5. The winning model's out-of-fold probabilities determine the final threshold. The holdout report is computed for the winner after both decisions. See the [architecture notes](ARCHITECTURE.md).

## Test the project

```bash
python -m pytest tests/modelbench -q
```

The [testing guide](TESTING.md) describes input validation, fold-local preprocessing, winner-only holdout access, reproducibility, and the Streamlit smoke test.

## What I would improve next

| Improvement | How I would check it |
| --- | --- |
| Add grouped and chronological splits for repeated customers or time-ordered records. | Assert zero group overlap and enforce chronological boundaries. |
| Support model and threshold selection under class-specific costs. | Evaluate expected cost on an untouched split with a predefined cost matrix. |
| Add repeated validation and probability calibration. | Compare score variation and calibration error across seeds. |
| Persist and compare experiments across sessions. | Reopen a report and verify its fingerprint, settings, and metric history. |

The current split assumes independent rows. Exclude IDs and features derived from the outcome. Repeatedly changing the experiment after viewing its holdout metrics can turn the holdout into an informal validation set.

## Study path

| Stage | Material |
| --- | --- |
| Learn | [Workbook](WORKBOOK.md) · [Theory](THEORY.md) |
| Practice | [Exercises and solutions](EXERCISES.md) |
| Review | [Interview and assessment](INTERVIEW.md) · [Testing](TESTING.md) |
