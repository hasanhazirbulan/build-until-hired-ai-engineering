# Day 1 explained solutions

1. There are four records and one missing income. The ages run from 24 to 51. The four observed labels comprise one `yes` and three `no`, giving fractions 0.25 and 0.75.
2. Use records `1,yes`, `2,`, and `3,no` under an `id,churn` header. Assert `report["target"]["missing"] == 1` and both fractions equal 0.5. Two labels contribute to the denominator. Dividing by three would leave the class distribution summing to 2/3.
3. Add `profile["missing_fraction"] = profile["missing"] / len(rows) if rows else None`. Assert `0.25` for the income fixture and `None` for a header-only file. The fraction is undefined when there are zero observations.
4. Track a global row count, per-column missing counts, and sets of still-possible inferred numeric types. Maintain numeric minima and maxima for candidate numeric types. Keep a target-frequency map. Exact unique counts and duplicate detection additionally need sets of distinct cell values and normalized row tuples. An approximate distinct-count sketch can bound memory if some error is acceptable.
