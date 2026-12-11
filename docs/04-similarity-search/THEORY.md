# Day 4 · Theory

Cosine rewards directional alignment. Euclidean distance rewards proximity in feature space. For query `[1, 0]`, vector `[5, 0]` has cosine 1 and distance 4, while `[1, 1]` has cosine about 0.707 and distance 1.

The numeric CSV engine scores every row. Day 4 also includes a lexical banking demo. It fits a sorted vocabulary once on the corpus, tokenizes the query, and counts each vocabulary term in every document and query. This makes the coordinate mapping shared and deterministic. Unseen query terms contribute no counts.

Recall at k divides the number of relevant IDs among the first k results by the number of known relevant IDs. It checks coverage of a judged set. Changing the order within those results leaves recall unchanged.

[Back to Day 4](README.md)
