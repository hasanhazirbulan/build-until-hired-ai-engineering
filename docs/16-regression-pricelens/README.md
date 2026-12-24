# Day 16 · PriceLens

Compare six regression models, inspect their errors, and generate price estimates with split-conformal prediction intervals. The local Streamlit app works with a CSV or a fixed 600-row synthetic property dataset.

## Demo

![PriceLens shows the three data partitions, six model scores, and calibrated holdout results](demo.gif)

The GIF replays a real seed-42 run. Linear regression won on training cross-validation. On the 120-row holdout it recorded **14,009.80 MAE**, **20,344.47 RMSE**, and **94.2% empirical interval coverage** at a **90% requested level**. The interval width was **61,976.10** in the synthetic target's units.

## What I built

- A regression workspace with six candidates, residual and actual-versus-predicted plots, and errors grouped by predicted price.
- A separate calibration set for finite-sample conformal intervals.
- Single-record and batch CSV predictions with interval bounds, session history, and JSON and CSV exports.

## What changed from Day 15

| Day 15 · ModelBench | Day 16 · PriceLens |
| --- | --- |
| Predict a binary label and tune a decision threshold. | Estimate a continuous target and calibrate an interval around it. |
| Rank classifiers by validation F1. | Rank regressors by mean validation MAE. |
| Inspect confusion matrix and ROC curve. | Inspect residuals, error slices, interval width, and coverage. |

## Run the project

From the repository root with Python 3.12:

```bash
python3 -m venv .venv-price-feature
source .venv-price-feature/bin/activate
python -m pip install -r requirements-price-feature.txt
python -m streamlit run apps/pricelens/app.py
```

Click **Run experiment** on the built-in dataset. Compare the models, then open **Estimate new prices** and enter `area=100`, `age=15`, and `district=Central`. To try your own data, upload a UTF-8 CSV with a numeric target. A prediction CSV needs the original feature columns, and the target column is optional.

## Evaluation workflow

```mermaid
flowchart LR
    Data["CSV or demo"] --> Split["60/20/20 split"]
    Split --> Train["Fit and rank using training folds"]
    Split --> Cal["Calibrate on separate residuals"]
    Train --> Cal
    Cal --> Holdout["Measure error and coverage"]
    Split --> Holdout
```

The plan uses independent rows. Calibration supports marginal coverage under exchangeability. The interval width is constant for a fitted run. Review observed coverage separately for different groups if the data distribution warrants it.

## Test the project

```bash
python -m pytest tests/price_feature/test_pricelens.py -q
```

The tests cover all six models, calibration ranks, invalid inputs, coverage arithmetic, single and batch prediction, and a Streamlit interaction. See the [workbook](WORKBOOK.md) for practice.

## What I would improve next

| Improvement | How I would verify it |
| --- | --- |
| Calibrate widths that vary across the predicted price range. | Compare interval width and coverage overall and by price band. |
| Add time-aware validation for dated listings. | Check chronological ordering of training, calibration, and holdout. |
| Add currency and unit metadata. | Verify prediction inputs and consistent units in exports. |
