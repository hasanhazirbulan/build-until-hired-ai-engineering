# Theory

- A JOIN can multiply rows. Sum line revenue at the line-item level and count distinct orders when reporting order counts.
- A LEFT JOIN preserves customers with no matching order. Filter on the missing order ID after the join.
- `RANK` gives the same rank to ties and skips gaps. `ROW_NUMBER` assigns each row a unique position using a deterministic secondary sort.
- Pearson measures linear association. Spearman ranks the values first and measures monotonic association. Neither coefficient establishes a causal effect.
- The two-sided conversion z-test compares independent binary outcomes. It pools the rate to compute the standard error under equal proportions and requires sufficient expected successes and failures.
- A Type I error rejects a true null. A Type II error fails to reject a false null. Statistical significance and business value answer different questions. Report absolute lift in percentage points.
- The Welch test compares two means without an equal-variance assumption. In this illustrative order-level comparison, repeat customers can violate independence.
