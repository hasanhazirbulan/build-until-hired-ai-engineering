# Day 05 · Interview

**Why cap concurrency?** It bounds simultaneous network calls and thread usage.

**Why preserve input order?** Downstream code can associate each result with its original request, even when requests finish in a different order.

**Why avoid retrying 404?** Repeating the same read usually cannot fix a missing resource.

[Back to Day 05](README.md)
