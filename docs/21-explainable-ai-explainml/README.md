# Day 21 · ExplainML

Investigate how a fitted model uses its features. ExplainML compares global permutation importance, local SHAP contributions, partial dependence and ICE, and bounded what-if inputs for churn classification and property-price regression.

## Demo

![Recorded random-forest churn model showing global importance, one SHAP explanation, and a bounded scenario](demo.gif)

The GIF uses a real run on the included synthetic churn dataset. Global importance reports the mean decrease in holdout ROC-AUC after shuffling a feature. Local SHAP values explain the predicted positive-class probability relative to a training background. [Recorded results](DEMO_RESULTS.md)

## What I built

- Three classifiers and two regressors in pipelines with train-only preprocessing.
- Holdout permutation importance in original feature names, and local SHAP contributions in encoded feature names.
- PDP and ICE curves for a numeric feature over its training percentiles.
- What-if changes limited to observed training ranges and categories, plus model card JSON and importance CSV exports.

## What changed from Day 20

| Day 20 · AnomalyWatch | Day 21 · ExplainML |
| --- | --- |
| Score unlabeled records for unusual behavior. | Explain fitted supervised models and their individual predictions. |
| Compare detectors and cutoff behavior. | Compare global importance, local attribution, and input-response curves. |
| Export scored events and alarms. | Export model metrics, assumptions, and feature importance. |

## Run the project

From the repository root with Python 3.12:

```bash
python3 -m venv .venv-interpretability
source .venv-interpretability/bin/activate
python -m pip install -r requirements-interpretability.txt
python -m streamlit run apps/explainml/app.py
```

Select **classification** and **Random forest classifier**, then choose **Train and explain**. Open the SHAP tab and compute an explanation for held-out row zero. For the demo scenario, change activity to the training median in the What-if tab. Switch to regression to try property prices. You can also upload a UTF-8 CSV up to 5 MB with 40–5,000 rows and 1–20 predictors.

## Explanation workflow

```mermaid
flowchart LR
    Data["Labeled CSV or fixture"] --> Split["Train and holdout"]
    Split --> Fit["Fit preprocessing and model"]
    Fit --> Explain["Importance, SHAP, and response curves"]
    Explain --> Card["Inspect predictions and export model card"]
```

Permutation importance and response curves use held-out rows. SHAP uses a small training background and explains the model's output in encoded feature space. Correlated inputs can distort isolated effects. Constrained scenarios describe changes in model output and may still form unusual combinations.

## Test the project

```bash
python -m pytest tests/explainml -q
```

The suite runs all five models, verifies SHAP additivity and PDP averaging, rejects invalid scenarios, checks model card exports, and exercises the Streamlit training flow.

## What I would improve next

| Improvement | How I would verify it |
| --- | --- |
| Group one-hot attributions by source column. | Verify additivity after regrouping and compare with raw-column importance. |
| Add conditional scenarios and correlated-feature diagnostics. | Compare results when preserving common feature relationships. |
| Track explanation stability across model versions. | Recompute identical rows on a fixed background and measure shifts in ranking and attribution. |

[Theory, worked exercises, and interview practice](WORKBOOK.md)
