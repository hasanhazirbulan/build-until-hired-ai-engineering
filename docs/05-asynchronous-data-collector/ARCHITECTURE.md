# Day 05 · Architecture

```mermaid
flowchart LR
    URLs["Ordered URLs"] --> Pool["Bounded workers"]
    Pool --> Fetch["Fetch and parse JSON"]
    Fetch -->|Transient failure| Backoff["Retry with backoff"]
    Backoff --> Fetch
    Fetch -->|Final outcome| Results["Ordered results"]
```

The worker pool consumes an iterator in the event loop. Each worker owns a URL until it gets a final outcome. Transport runs in threads and returns one JSON value. The result buffer belongs to the caller and preserves input index, including duplicate URLs.

[Back to Day 05](README.md)
