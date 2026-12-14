# Day 06 · Architecture

```mermaid
flowchart LR
    Cases["Named cases"] --> Call["Execute callable"]
    Call --> Compare["Compare value or exception"]
    Compare --> Outcomes["Record pass or fail"]
    Outcomes --> Summary["JSON summary and exit code"]
```

A Case carries a callable plus an expected value, comparator, or exception type. The runner records one Outcome for each case. The CLI summarizes outcomes as JSON and uses a nonzero exit status if a case fails. Standard unittest discovery runs the toolkit's own regression tests.

[Back to Day 06](README.md)
