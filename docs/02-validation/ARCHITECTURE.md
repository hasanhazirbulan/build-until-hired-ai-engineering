# Day 2 · Architecture

```mermaid
flowchart LR
    Input["JSON contract and CSV"] --> Parse["Check schema and headers"]
    Parse --> Operation["Convert cells and apply rules"]
    Operation --> Output["Return issue records"]
```

Follow [validation.py](../../ai_engineering/validation.py) from schema checks to header rules.

Follow the [implementation walkthrough](IMPLEMENTATION.md) to trace the interface between stages.

[Back to Day 2](README.md)
