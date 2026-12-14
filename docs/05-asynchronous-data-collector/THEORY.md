# Day 05 · Theory

Concurrency overlaps I/O wait. The event loop schedules workers, while `asyncio.to_thread` runs blocking HTTP calls outside the event loop. A retry waits cooperatively, and deterministic output comes from storing results by input index. A socket timeout limits individual blocking operations, so the total wall-clock duration can be longer.

[Back to Day 05](README.md)
