# Day 05 · Workbook

Budget 3–4 hours. Spend 45 minutes understanding coroutines and threads, 60 minutes tracing fetch and retry behavior, 45 minutes on tests, and the remaining time on exercises.

- [ ] The local demo returns two successes and a 404 in input order.
- [ ] A transient failure can recover or exhaust the configured retry limit.
- [ ] Automated tests verify bounded parallelism.

**CV bullet:** Built a bounded asynchronous JSON collector with configurable retries, stable result ordering, and per-request failure reporting.

**Stretch task:** Add jitter using an injectable random source and test its delay bounds.

**Reflection:** Which errors would you handle through retry, and which require fixing the input or endpoint?

[Back to Day 05](README.md)
