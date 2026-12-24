# Day 17 · FeatureForge

Measure whether a feature recipe improves binary classification on consistent splits. FeatureForge compares raw, engineered, and selected inputs with a common logistic-regression model in a local Streamlit workspace.

## Demo

![FeatureForge shows derived features, three validation scores, and the winning pipeline's holdout F1](demo.gif)

The GIF replays the seed-42 synthetic conversion experiment with variance selection. Raw features scored **0.873 mean validation F1**. Engineered and selected features both scored **0.880**, so the earlier engineered candidate won the tie. Its 120-row holdout F1 was **0.939**. Scores describe a fixture built with a spend-to-visits signal.

## What I built

- A feature recipe with signed logs, safe ratios, interactions, date parts, and missing indicators.
- Four selectors fitted within folds. These use variance, correlation, mutual information, or L1-regularized weights.
- A comparison dashboard with a transformation preview, missing-value counts, correlation heatmap, feature distributions, F1 differences from baseline, and coefficient magnitude.
- Feature lineage through the generated column names and final model inputs, plus CSV and JSON report exports.

## What changed from Day 16

| Day 16 · PriceLens | Day 17 · FeatureForge |
| --- | --- |
| Change the regression model and compare errors. | Keep the classifier fixed and change its inputs. |
| Evaluate the calibrated interval on holdout. | Evaluate the winning feature pipeline on holdout. |
| Inspect price residuals and coverage. | Inspect missingness, correlation, and the features retained by the pipeline. |

## Run the project

From the repository root, install the shared requirements for Days 16 and 17 in a Python 3.12 environment:

```bash
python3 -m venv .venv-price-feature
source .venv-price-feature/bin/activate
python -m pip install -r requirements-price-feature.txt
python -m streamlit run apps/featureforge/app.py
```

Select **variance** to reproduce the GIF and click **Compare feature pipelines**. Expand the recipe preview to inspect derived features before training. Upload a CSV and select a binary target and positive label to try another dataset. Select the first two numeric recipe fields in numerator and denominator order to control their ratio.

## Evaluation workflow

```mermaid
flowchart LR
    Data["CSV or demo"] --> Split["Train and holdout split"]
    Split --> Compare["Compare three pipelines in shared folds"]
    Compare --> Select["Choose by mean validation F1"]
    Select --> Test["Refit and evaluate on holdout"]
    Split --> Test
```

The engineering recipe uses row-level calculations. The imputer, scaler, encoder, selector, and classifier learn only from each fold's training rows. The preview displays descriptive statistics over the input and does not fit the model. Coefficient magnitude describes the fitted linear model and can be unstable with correlated predictors.

## Test the project

```bash
python -m pytest tests/price_feature/test_featureforge.py -q
```

The tests cover all selectors, invalid ratio and date inputs, feature-name collisions, duplicate correlation columns, validation-based selection, and a Streamlit interaction. See the [workbook](WORKBOOK.md) for practice.

## What I would improve next

| Improvement | How I would verify it |
| --- | --- |
| Measure feature-selection stability across folds. | Compare selected sets across folds and report agreement. |
| Support grouped splits for repeated customers. | Verify that no customer crosses the training and holdout boundary. |
| Extend lineage with structured derivations and units. | Trace an exported model input to its source columns and recipe parameters. |
