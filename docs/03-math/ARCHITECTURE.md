# Day 3 · Architecture

```mermaid
flowchart LR
    Input["Finite numeric input"] --> Parse["Compute feature statistics"]
    Parse --> Operation["Apply feature scaling"]
    Operation --> Output["Inspect transformed values"]
```

Calculate mean, population variance, and standard deviation for `[10, 20, 30]`.

Follow the [implementation walkthrough](IMPLEMENTATION.md) to trace the interface between stages.

[Back to Day 3](README.md)
