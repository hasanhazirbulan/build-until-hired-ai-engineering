# Day 4 · Common mistakes

| Mistake | Consequence | Correction |
| --- | --- | --- |
| Sort both metrics in ascending score order | Cosine returns the least aligned results first | Negate cosine for ascending selection |
| Build a second vocabulary for the query | Columns refer to different terms | Reuse the corpus vocabulary |
| Treat a single perfect demo score as general evidence | Evaluation misses unfamiliar queries | Add labeled queries with synonyms and unrelated terms |

[Back to Day 4](README.md)
