# Day 07 · Daily assessment

Run the [quickstart](README.md) and save the status code, a relevant response field, and the reasoning for each check.

| Check | Expected evidence |
| --- | --- |
| Create and retrieve | 201 with a Location header, then 200 with the same dataset ID |
| Profile the customer CSV | Income has one missing value |
| Reject malformed CSV | HTTP 400 and no new dataset in the list |
| Compare metrics on the vector fixture | Query `[1, 0]` ranks `aligned` first by cosine and `near` first by Euclidean distance |
| Confirm persistence | An uploaded dataset remains accessible after restarting against the same storage path |
| Delete and retrieve | HTTP 204 followed by HTTP 404 |

Explain what happens when a file rename succeeds and a SQLite write fails. Give yourself one point per reproduced check and one point for a correct explanation of cleanup. Use the [weekly assessment](WEEKLY_ASSESSMENT.md) to connect the results to earlier days.

[Back to Day 07](README.md)
