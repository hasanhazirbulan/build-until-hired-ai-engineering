# Day 4 workbook · Similarity Search Engine

## Objective and timebox

In 4–5 hours, turn the Day 3 vector functions into an exact retrieval CLI. Use exact rankings as a baseline for evaluating faster search methods. Day 5's asynchronous collector introduces a way to fetch records that can later feed an ingestion pipeline.

## Research questions

1. What does cosine measure when document vectors are positive scalar multiples? Verify the answer by calculating two dot products and two norms. [scikit-learn cosine similarity reference](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)
2. How does heap selection behave when k is small compared with the dataset? Compare `nsmallest` with sorting all scores for k = 5 and k = n. [Python heapq documentation](https://docs.python.org/3/library/heapq.html)
3. What happens if query coordinates use a different feature order from the dataset? Design a schema check that can detect this with named inputs.
4. When is a deterministic tie break valuable? Explain how it affects test reproducibility and pagination.

## Implementation milestones

| Time | Build and verify |
| --- | --- |
| 45 min | Define the input CSV, vector types, metric options, and error cases. |
| 60 min | Reuse Day 3 metrics and verify a fixture where they disagree on the best match. |
| 60 min | Implement top-k selection, test ties, and wire up the CLI. |
| 75–135 min | Run acceptance checks, do the exercises, and rehearse the portfolio demo. |

## MVP acceptance criteria

- [ ] Cosine ranks `aligned` first and `same-direction` second for query `[1, 0]` with k = 2.
- [ ] Euclidean ranks `near` first for the same query.
- [ ] k greater than the candidate count returns every candidate in order.
- [ ] Invalid dimensions, metric, k, IDs, or feature values produce clear errors. Zero vectors are rejected for cosine.
- [ ] JSON results include scores and feature order. The test suite passes from the repo root.

Run the commands in the [README](README.md), including the automated suite.

## Portfolio and interview output

Demo the same query under both metrics. Use the JSON scores to explain why the first result changes.

**CV bullet** — Built an exact top-k vector retrieval CLI in Python with cosine and Euclidean ranking, heap-based selection, and deterministic tie handling.

**Interview talking point** — Explain how exact retrieval can provide reference rankings for measuring approximate search recall at k.

## Stretch goals

- Benchmark selection against a full sort at k = 1, 10, and n. Verify the rankings match before comparing timings.
- Stream rows and measure peak memory. Document what state you still retain for duplicate IDs.
- Cache norms for repeat cosine queries. Benchmark the same fixture over many queries.

## Reflection

- Which metric suited the sample, and what changes if magnitude carries information?
- Where does runtime grow with the number of dimensions?
- Which validation errors belong upstream before records reach the search engine?
