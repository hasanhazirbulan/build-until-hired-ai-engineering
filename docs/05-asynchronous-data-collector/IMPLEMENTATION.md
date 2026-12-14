# Day 05 · Implementation

1. Read [collector.py](../../ai_engineering/collector.py). Trace URL and option validation before workers start.
2. Follow one URL through a capped read, strict JSON conversion, and the result model.
3. Follow a 503 through asynchronous backoff, then a 404 through final error reporting.
4. Run the [local demo](../../examples/async_collector_demo.py) and compare its output with the README.

[Back to Day 05](README.md)
