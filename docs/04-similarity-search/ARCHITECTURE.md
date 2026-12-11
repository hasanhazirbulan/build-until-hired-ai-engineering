# Day 4 · Architecture

```mermaid
flowchart LR
    Input["Banking corpus and query"] --> Parse["Fit vocabulary and count terms"]
    Parse --> Operation["Score exact cosine matches"]
    Operation --> Output["Rank results and measure recall"]
```

Inspect [the synthetic banking dataset](../../data/banking_documents.json). Compute the count for the word card in one document.

Follow the [implementation walkthrough](IMPLEMENTATION.md) to trace the interface between stages.

[Back to Day 4](README.md)
