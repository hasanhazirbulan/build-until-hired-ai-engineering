# Day 20 · AnomalyWatch

Compare statistical and machine-learning detectors on chronological sensor, transaction, or monitoring records. The app learns a reference from earlier observations, calibrates an alert threshold on the next block, and scores later events.

## Demo

![Recorded anomaly detection experiment showing chronological partitions, six detectors, and holdout alerts](demo.gif)

The GIF replays a seeded synthetic sensor experiment. The holdout labels are used for reporting precision, recall, and ranking quality. [Recorded metrics](DEMO_RESULTS.md)

## What I built

- Three synthetic scenarios and a UTF-8 CSV workflow with optional binary labels.
- Z-score, IQR, MAD, Isolation Forest, novelty-mode Local Outlier Factor, and One-Class SVM.
- A chronological 60/20/20 workflow. Imputation and scaling are fitted on training rows, and the cutoff comes from validation scores.
- A holdout timeline with detector-specific thresholds, a view of flagged events, and CSV and JSON downloads.

## What changed from Day 19

| Day 19 · ClusterScope | Day 20 · AnomalyWatch |
| --- | --- |
| Describe groups across a customer corpus. | Score later events against a historical reference. |
| Inspect separation, density, and cluster stability. | Inspect alerts, cutoff behavior, and optional detection metrics. |
| Summarize and export segment assignments. | Export scored events and the signals that triggered alerts. |

## Run the project

From the repository root with Python 3.12:

```bash
python3 -m venv .venv-interpretability
source .venv-interpretability/bin/activate
python -m pip install -r requirements-interpretability.txt
python -m streamlit run apps/anomalywatch/app.py
```

Select **Sensors** and all six detectors to reproduce the demo. Set the target validation alert fraction to 5%. For your own CSV, choose an ISO timestamp, numeric predictors, and an optional 0/1 ground-truth column. Uploads up to 5 MB and 50–10,000 rows are supported. Identical timestamps keep input row order.

## Evaluation workflow

```mermaid
flowchart LR
    Data["Order events by time"] --> Split["Split 60/20/20"]
    Split --> Train["Fit preprocessing and detector"]
    Train --> Cal["Choose cutoff from validation"]
    Cal --> Test["Score holdout and export alerts"]
```

Alert rates can change when the score distribution drifts or several scores tie at the threshold. Detector scores have different scales. Compare label-based metrics and alert counts within a shared split.

## Test the project

```bash
python -m pytest tests/anomalywatch -q
```

The suite covers all six detectors, chronological splits, invalid input, optional labels, single-class holdouts, cutoff isolation, and the dashboard interaction.

## What I would improve next

| Improvement | How I would verify it |
| --- | --- |
| Add rolling windows and drift monitoring. | Replay successive time windows and measure alert-rate changes. |
| Estimate operational alert cost. | Compare missed events and false positives under a declared review budget. |
| Explain individual detection scores. | Check whether feature-level explanations agree with injected event changes. |

[Theory, worked exercises, and interview practice](WORKBOOK.md)
