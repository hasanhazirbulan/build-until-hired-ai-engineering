# Recorded demo

Seed 42, 2,500 synthetic customers, k = 4, DBSCAN epsilon = 0.50 and minimum samples = 8. Scores exclude DBSCAN noise. Stability compares full-fit labels with a fresh fit on one 80% sample.

| Method | Clusters | Noise rows | Silhouette | Stability ARI |
| --- | ---: | ---: | ---: | ---: |
| NumPy K-Means | 4 | 0 | 0.484 | 0.999 |
| K-Means | 4 | 0 | 0.484 | 0.999 |
| DBSCAN | 1 | 0 | — | — |
| Agglomerative | 4 | 0 | 0.477 | 0.910 |
| Gaussian mixture | 4 | 0 | 0.465 | 1.000 |

DBSCAN merges the fixture into one cluster at epsilon 0.50, where silhouette is undefined. With epsilon 0.20 and the same minimum samples, it finds 18 clusters, marks 104 of 2,500 customers as noise, and scores 0.118 silhouette on the remaining 2,396 rows.
