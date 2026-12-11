# Day 4 exercises

1. Calculate the cosine and Euclidean scores for the sample query against `near` and `aligned`. Predict which metric returns which first.
2. Add a row `aaa,10,0`. Predict the first two cosine results. Write a regression test that distinguishes sorting by ID from sorting by input order.
3. Explain what happens if an invalid row comes last and k is 1. Confirm the behavior using an invalid numeric value.
4. For one query, the exact top three are A, B, C and the approximate top three are B, C, D. Calculate recall at 3 and explain what changes if you swap B and C in the approximate ranking.
