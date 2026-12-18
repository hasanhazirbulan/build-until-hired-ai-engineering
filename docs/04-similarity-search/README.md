# Day 4 · Similarity Search Engine

Find the exact top-k matches for a numeric query vector. The engine reuses Day 3's cosine similarity and Euclidean distance and reads vectors through the shared CSV loader. Try both metrics against the same fixture to see how metric choice changes retrieval.

```mermaid
flowchart LR
    Data["CSV feature vectors"] --> Score["Score every candidate"]
    Query["Query and metric"] --> Score
    Score --> Rank["Select top k"]
    Rank --> JSON["Ranked JSON results"]
```

Run from the repository root with Python 3.10+.

```bash
python3 -m ai_engineering search examples/vectors.csv 1 0 --k 2
python3 -m ai_engineering search examples/vectors.csv 1 0 --metric euclidean --k 2
python3 -m unittest discover -s tests -v
```

## Project retrospective

**Problem.** Similarity rank depends on what 'close' means, so a search feature needs an explicit metric choice.

**Engineering decision & trade-off.** Reuse validated numerical primitives and perform exact scoring with bounded top-k selection; exactness makes the baseline interpretable but visits every coordinate.

**What changed / evidence.** The example ranks aligned first by cosine (1) and near first by Euclidean distance (1), demonstrating different metric semantics.

**What I would do differently today.** Create a labeled multi-query benchmark, measure recall and latency by corpus size, then compare approximate indexing to the exact baseline.


## Input and output

The first CSV header must be `id`. Each remaining header names one numeric coordinate, in the same order as the query. IDs must be nonempty and unique. Empty or nonfinite coordinates cause an error, as does any zero vector used with cosine. Euclidean distance accepts zero vectors. The command writes JSON with metric, ordered feature names, candidate count, and results. An invalid input exits 2 and sends the diagnostic to stderr. A header-only CSV returns an empty result for a valid query.

| Metric | Best score | First result for query `[1, 0]` |
| --- | --- | --- |
| Cosine | Highest | `aligned` with score 1 |
| Euclidean | Lowest | `near` with distance 1 |

The query and `aligned = [5, 0]` point in the same direction. The point `near = [1, 1]` is only one coordinate unit away. Equal computed scores break ties by ascending ID. If k exceeds the dataset size, the engine returns all candidates.

## Implementation walkthrough

[The search module](../../ai_engineering/search.py) converts the query to a finite vector, then scores each row with the metric selected from [Day 3](../03-math/README.md). For cosine it uses the negative score as the ranking key, letting both metrics use the same ascending selection. The original score is returned. For n rows with d coordinates, scoring visits all n × d coordinates. For a small k, heap-based selection retains k ranking entries and takes up to O(n log(k + 1)) ranking work. The CSV loader still materializes the dataset and ID uniqueness uses an additional set.

Continue with the [workbook](WORKBOOK.md), [exercises](EXERCISES.md), [explained solutions](SOLUTIONS.md), and [interview questions](INTERVIEW.md).

## Worked example in the chart

![Exact cosine and Euclidean rankings for one query](images/metric-rankings.svg)

Each panel puts its best match at the top. The same query ranks aligned first by cosine and near first by Euclidean distance. The score axes have different units.

## Banking document demo

```bash
python3 -m examples.similarity_search_demo
```

The demo uses synthetic banking documents, a count-vector vocabulary, and one labeled recall check.

## Study guides

- [Theory](THEORY.md)
- [Research questions and references](RESEARCH.md)
- [Architecture](ARCHITECTURE.md)
- [Implementation walkthrough](IMPLEMENTATION.md)
- [Testing guide](TESTING.md)
- [Common mistakes](COMMON_MISTAKES.md)
- [Daily assessment](DAILY_ASSESSMENT.md)
