# Day 3 workbook · Mathematical Operations Library

## Objective and timebox

In 4–5 hours, implement statistical summaries, feature scaling, and vector comparisons from first principles. Start with a numeric feature from a Day 2 dataset that passed validation. Age is complete in the sample. Income has a missing value, so choose an explicit missing-value policy before using its values in a calculation. Reuse the vector functions in Day 4 similarity search.

## Research questions

1. Why do sample variance and population variance divide by different counts? Calculate both on the same short list. [Python statistics documentation](https://docs.python.org/3/library/statistics.html)
2. What precision and range risks arise in floating-point summation and Euclidean norms? Compare naive formulas with `math.fsum` and `math.hypot` on inputs with different magnitudes. [Python math documentation](https://docs.python.org/3/library/math.html)
3. How can mismatched vector lengths cause silent errors? Compare normal `zip` with `zip(..., strict=True)`. [Python built-in functions documentation](https://docs.python.org/3/library/functions.html#zip)
4. Why must scaling parameters come from the training split? Work an example where a held-out value exceeds the training maximum. [scikit-learn preprocessing and leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html)

## Implementation milestones

| Time | Build and verify |
| --- | --- |
| 60 min | Write mean, variance, and standard deviation. Compare small examples with hand calculations and the standard library. |
| 60 min | Add z-score and min–max scaling. Cover constant vectors and explain fitting on training values. |
| 60 min | Implement dot product, Euclidean distance, and cosine similarity. Verify orthogonality, symmetry, opposite directions, and dimension checks. |
| 60–120 min | Run the CLI and tests, complete the exercises, and connect the vector functions to a simple nearest-neighbor example. |

Use the [formula table and architecture diagram](README.md) alongside the [exercises](EXERCISES.md), [explained solutions](SOLUTIONS.md), and [interview questions](INTERVIEW.md).

## MVP acceptance criteria

- [ ] For `[1, 2, 3]`, the mean is 2, population variance is approximately 2/3, and sample variance is 1.
- [ ] Min–max scaling returns `(0, 0.5, 1)` for `[1, 2, 3]`. Both scalers map a constant vector to zeros.
- [ ] Euclidean distance from `[0, 0]` to `[3, 4]` is 5. Cosine similarity of orthogonal vectors is approximately 0.
- [ ] Empty vectors, nonfinite entries, dimension mismatches, and zero-vector cosine raise errors.
- [ ] The CLI prints a JSON statistics report, and floating-point tests use tolerances where appropriate.

```bash
python3 -m ai_engineering math 1 2 3
python3 -m unittest discover -s tests -v
```

## Portfolio and interview output

Record an example where the same vectors rank differently under Euclidean distance and cosine similarity. Explain which comparison fits the intended retrieval task.

**CV bullet:** Implemented a dependency-free Python library for summary statistics, feature normalization, and vector similarity, with automated tests for numerical edge cases.

**Interview talking point:** Explain why cosine similarity between positive scalar multiples stays the same while Euclidean distance can change. Describe how computing scaling parameters before splitting data can leak information.

## Stretch goals

- Implement separate fit and transform operations for both scalers. Test held-out values above and below the training range.
- Build a three-candidate ranking using cosine and Euclidean distance. Verify ties and compare the number of coordinate operations as you increase candidate count.

## Reflection

- Which inputs need an explicit policy, and why?
- What did the standard library comparison reveal about test tolerances?
- What would you measure before choosing a distance metric for Day 4?
