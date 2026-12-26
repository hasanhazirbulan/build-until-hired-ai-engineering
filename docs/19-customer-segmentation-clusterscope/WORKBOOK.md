# ClusterScope workbook

## Theory and architecture

Recency is the number of days since the customer's last transaction, relative to the day after the dataset's latest date. Frequency counts transaction rows and monetary value sums their amounts. The [engine](../../src/clusterscope/studio.py) learns preprocessing from the clustering corpus, then fits the chosen method in standardized space.

K-Means minimizes squared distances to cluster centers. DBSCAN connects dense neighborhoods and marks unsupported points as noise. Agglomerative clustering merges groups bottom-up. Gaussian mixtures model component membership probabilistically. Silhouette and separation metrics assess geometric structure, while adjusted Rand index compares assignments even when numeric cluster IDs change.

## Exercises and worked solutions

1. **If visits occur on January 1 and 3, and the latest date in the corpus is January 5, what's the recency?** The reference date is January 6, so recency is three days.
2. **Why scale spend before comparing it with visit counts?** Euclidean distance otherwise gives the feature with large numeric magnitudes more influence.
3. **What does a high silhouette with substantial noise tell you?** The scored points are relatively separated under the metric. Examine how many points the method omitted before comparing it with another algorithm.
4. **Why can two stable runs use different cluster IDs?** Labels are arbitrary. Adjusted Rand index compares which pairs of rows stay together.
5. **Does a clear PCA plot prove separation in all features?** PCA shows a two-dimensional linear projection. Inspect the full-space metrics and segment summaries as well.

## Interview and assessment

Reproduce the demo, adjust DBSCAN epsilon twice, and record how cluster count, coverage, and stability move. Describe one useful follow-up question for each segment using its original-unit median profile.

**CV bullet** — Built an interactive customer segmentation workspace with RFM aggregation, five clustering algorithms, PCA visualization, stability checks, and CSV exports.
