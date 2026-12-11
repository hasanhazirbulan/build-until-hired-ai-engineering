# Day 4 explained solutions

1. With query `[1, 0]`, `near` has cosine 1/√2 and distance 1. `aligned` has cosine 1 and distance 4. Cosine ranks `aligned` first and Euclidean ranks `near` first.
2. The three aligned vectors score 1. Ascending ID order is `aaa`, `aligned`, `same-direction`. Put `aaa` last in the fixture and assert that it appears first with k = 2.
3. A top-k heap limits the ranking entries kept in memory. The engine still reads and scores every candidate. A trailing row such as `broken,not-a-number,0` triggers a row diagnostic and exit code 2, with no JSON output.
4. The intersection is {B, C}. Recall at 3 is 2/3. Swapping B and C leaves the retrieved set unchanged. Use a rank-sensitive metric when ordering within the top k matters.
