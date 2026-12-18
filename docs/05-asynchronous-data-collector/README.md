# Day 05 · Asynchronous Data Collector

Fetch JSON from HTTP endpoints with a bounded worker pool and preserve successful records when another endpoint fails.

```mermaid
flowchart LR
    URLs["Ordered URLs"] --> Pool["Bounded workers"]
    Pool --> Fetch["Fetch and parse JSON"]
    Fetch -->|Transient failure| Backoff["Retry with backoff"]
    Backoff --> Fetch
    Fetch -->|Final outcome| Results["Ordered results"]
```

## Project retrospective

**Problem.** An HTTP data collection job should not discard successful records when one endpoint fails.

**Engineering decision & trade-off.** Use bounded concurrency, transient retry/backoff and ordered outcomes; cap payload size and surface partial failure.

**What changed / evidence.** The demo preserves two valid JSON records alongside an HTTP 404; partial failure yields exit code 1.

**What I would do differently today.** Measure throughput and rate-limit behavior, add cancellation and retry jitter, and persist checkpoints for long-running ingestion.


## Try it

```bash
python3 -m examples.async_collector_demo
python3 -m ai_engineering.collector --help
```

| Input | Attempts | Outcome |
| --- | ---: | --- |
| /one | 1 | JSON record |
| /missing | 1 | HTTP 404 |
| /two | 1 | JSON record |

Use URLs you control or are authorized to query. The collector uses a 1 MB response cap and returns exit code 1 for partial failure or 2 for invalid CLI input.

## Study path

- [Theory](THEORY.md)
- [Research](RESEARCH.md)
- [Architecture](ARCHITECTURE.md)
- [Implementation](IMPLEMENTATION.md)
- [Testing](TESTING.md)
- [Exercises](EXERCISES.md)
- [Worked solutions](SOLUTIONS.md)
- [Interview](INTERVIEW.md)
- [Common mistakes](COMMON_MISTAKES.md)
- [Daily assessment](DAILY_ASSESSMENT.md)
- [Workbook](WORKBOOK.md)
