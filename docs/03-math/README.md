# Day 3 · Mathematical Operations Library

[Daily workbook](WORKBOOK.md)

Build the numerical primitives behind feature scaling and similarity search. Budget 4–5 hours. Work the equations by hand, verify them against the implementation, and test degenerate inputs before moving on.

```mermaid
flowchart TD
    Input["Validated numeric input"] --> Stats["Mean and variance"]
    Input --> Vectors["Pairwise vector operations"]
    Stats --> Scaling["Z-score and min–max scaling"]
    Vectors --> Similarity["Distance and similarity scores"]
```

## Project retrospective

**Problem.** Scaling and retrieval become difficult to debug when numerical primitives are treated as black boxes.

**Engineering decision & trade-off.** Implement explicit statistics and vector operations with finite-input and dimensionality checks; make zero-vector cosine an error rather than an arbitrary score.

**What changed / evidence.** Worked examples verify mean 2 for [1,2,3], distance 5 for the 3–4–5 vector, and cosine 0 for orthogonal vectors.

**What I would do differently today.** Use numerically stable algorithms for extreme magnitudes and separate scaler fitting from transformation to avoid leakage. Compare against a mature numerical library.


## Run the project

```bash
python3 -m ai_engineering math 1 2 3
python3 -c 'from ai_engineering.maths import cosine, dot, euclidean; print(dot([1, 2], [3, 4]), euclidean([0, 0], [3, 4]), cosine([1, 0], [0, 1]))'
```

| Function | Calculation | Example |
| --- | --- | --- |
| `mean` | Sum divided by count | `[1, 2, 3]` → 2 |
| `variance` | Sum of squared deviations divided by n, or n−1 with `sample=True` | Population variance → 2/3 |
| `stddev` | Square root of variance | Population standard deviation → √(2/3) |
| `zscore` | Subtract mean and divide by population standard deviation | Middle value → 0 |
| `minmax` | Subtract minimum and divide by range | `[1, 2, 3]` → `(0, 0.5, 1)` |
| `dot` | Sum of pairwise products | `[1, 2]` and `[3, 4]` → 11 |
| `euclidean` | Square root of the sum of squared differences | `[0, 0]` and `[3, 4]` → 5 |
| `cosine` | Dot product divided by both vector norms | Orthogonal unit vectors → 0 |

[The library](../../ai_engineering/maths.py) checks finite inputs and enforces equal vector lengths. Constant features map to zeros in both scalers. Cosine similarity raises an error for a zero vector because that vector has no direction. The implementation uses floating-point arithmetic. Very large results can exceed the representable range.

For supervised learning, compute scaling parameters on the training split and apply the same parameters to validation and test splits. This library's one-shot scalers fit and transform their input in a single call. Keep separate fitted parameters when integrating the formulas into a training pipeline.

Continue with [exercises](EXERCISES.md), [explained solutions](SOLUTIONS.md), and [interview questions](INTERVIEW.md). Dot product, Euclidean distance, and cosine similarity carry forward to the [Day 4 Similarity Search Engine](../04-similarity-search/README.md).

## Worked example in the chart

![Raw, min–max scaled, and z-score values for the same feature](images/feature-scaling.svg)

For values 10, 20, and 30, min–max maps the endpoints to 0 and 1. Z-score centers the middle value at 0 and places the ends about 1.225 standard deviations from the mean.

## Study guides

- [Theory](THEORY.md)
- [Research questions and references](RESEARCH.md)
- [Architecture](ARCHITECTURE.md)
- [Implementation walkthrough](IMPLEMENTATION.md)
- [Testing guide](TESTING.md)
- [Common mistakes](COMMON_MISTAKES.md)
- [Daily assessment](DAILY_ASSESSMENT.md)
