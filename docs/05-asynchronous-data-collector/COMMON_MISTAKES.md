# Day 05 · Common mistakes

| Mistake | Fix |
| --- | --- |
| Call blocking HTTP directly in a coroutine | Move it to a worker thread |
| Retry every exception | Classify transient HTTP and transport errors |
| Append results by completion order | Place results at their input index |

[Back to Day 05](README.md)
