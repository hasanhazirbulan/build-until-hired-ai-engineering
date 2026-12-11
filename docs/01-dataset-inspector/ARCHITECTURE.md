# Day 1 · Architecture

```mermaid
flowchart LR
    Input["CSV record"] --> Parse["Normalize cells"]
    Parse --> Operation["Update column profiles"]
    Operation --> Output["Emit JSON report"]
```

Open [inspector.py](../../ai_engineering/inspector.py). Follow one column from blank filtering through type inference and extrema.

Follow the [implementation walkthrough](IMPLEMENTATION.md) to trace the interface between stages.

[Back to Day 1](README.md)
