# Day 19 · ClusterScope

Explore customer segments without labels. ClusterScope converts transactions into recency, frequency, and monetary value, compares five clustering methods, and exports each customer's segment assignment.

## Demo

![Recorded PCA projections from five clustering methods on the same 2,500 synthetic customers](demo.gif)

Each frame uses the same seed-42 synthetic customers. Colors represent fitted cluster IDs and gray marks DBSCAN noise. Read the scored-row counts alongside the internal metrics because DBSCAN can leave some rows unassigned. [Recorded metrics](DEMO_RESULTS.md)

## What I built

- A reproducible transaction fixture with **2,500 customers** and an RFM aggregation path for uploaded data.
- Median imputation and standardization before distance-based analysis.
- An educational NumPy K-Means implementation with seeded initialization, convergence tracking, and empty-center reseeding, alongside scikit-learn K-Means, DBSCAN, agglomerative clustering, and a Gaussian mixture.
- Silhouette, Davies–Bouldin, Calinski–Harabasz, and label-permutation-invariant stability checks. The Gaussian mixture also reports BIC and AIC.
- An interactive PCA plot, segment means and medians in original units, and exports for assignments, profiles, and metrics.

## What changed from Day 18

| Day 18 · TuneLab | Day 19 · ClusterScope |
| --- | --- |
| Compare search strategies against a labeled classification objective. | Compare clustering methods on an unlabeled customer table. |
| Select using validation F1, then measure holdout performance. | Inspect internal scores, noise, and subsample stability. |
| Persist a history of candidate configurations. | Export row assignments and summarize customer behavior by segment. |

## Run the project

From the repository root with Python 3.12:

```bash
python3 -m venv .venv-clusterscope
source .venv-clusterscope/bin/activate
python -m pip install -r requirements-clusterscope.txt
python -m streamlit run apps/clusterscope/app.py
```

1. Click **Analyze segments** to compare K-Means and DBSCAN on the built-in fixture.
2. Select all five algorithms to reproduce the demo. Use four clusters, epsilon 0.50, and eight minimum samples.
3. Inspect a method's PCA plot and cluster profiles. Download the assignments CSV to examine individual rows.
4. To use your own CSV, choose numeric customer-level features or upload transaction rows with `customer_id`, `date` in ISO format, and a nonnegative `amount`. The file limit is 5 MB. The clustering workspace accepts 3–5,000 customers and up to 30 selected features.

## Analysis workflow

```mermaid
flowchart LR
    Input["Transactions or customer CSV"] --> Prep["Aggregate RFM, impute, and scale"]
    Prep --> Fit["Fit alternative clusters"]
    Fit --> Inspect["Inspect scores, stability, and PCA"]
    Inspect --> Export["Export profiles and assignments"]
```

Clustering uses the full standardized feature space. The 2D PCA plot is a display projection. Segment profiles use original feature units. Noise is reported separately, and internal metrics are unavailable when fewer than two scored clusters remain.

## Test the project

```bash
python -m pytest tests/clusterscope -q
```

The suite exercises upload-oriented validation, RFM arithmetic, all algorithms, all-noise DBSCAN, projection and row exports, and the Streamlit workflow.

## What I would improve next

| Improvement | How I would check it |
| --- | --- |
| Compare clusters over several resamples and time windows. | Report a stability distribution and inspect drift in segment profiles. |
| Evaluate scaling and feature transforms for skewed spending. | Compare stability, noise, and profile consistency across preprocessing choices. |
| Track business outcomes for each proposed segment. | Validate whether segments behave differently on future data before targeting them. |

[Theory, exercises, worked solutions, and interview practice](WORKBOOK.md)
