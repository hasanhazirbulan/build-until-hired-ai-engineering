# Day 1 exercises

1. Before running the CLI, calculate the row count, missing income, age range, and churn class fractions for `examples/customers.csv`. Then confirm each prediction with the JSON report.
2. Create a CSV with target labels `yes`, blank, and `no`. Predict the missing count and class fractions. Add a test that guards the chosen denominator.
3. Add a `missing_fraction` field to each column's profile. Define the output for a header-only CSV and add a test for it.
4. Design a streaming profiler. List the counters needed for each column and identify which operations still require memory that grows with the input.
