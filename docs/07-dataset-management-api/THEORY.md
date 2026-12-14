# Theory

## Transport and domain outcomes

HTTP 201 means a dataset was created and Location identifies it. HTTP 204 confirms deletion with an empty body. HTTP 400 reports unreadable CSV, 413 reports a file beyond the byte limit, 415 reports an unsupported extension, and 422 reports an invalid request or unusable analysis input. A completed validation with violations is a successful computation and returns 200 with `valid: false`.

## Data consistency

SQLite can commit its own metadata atomically. Publishing a file and inserting a row have separate failure points. Day 07 stages the CSV beside its final destination, validates it, publishes under its generated UUID, and cleans up on an insertion error. An in-process lock serializes file lifecycle operations. A process crash can leave orphaned files or tombstones. Production recovery would reconcile those files against the database at startup.

## Ranking

Each row starts with a unique ID followed by numeric features in query-coordinate order. Cosine ranks high scores first and Euclidean ranks short distances first. Given `[1,0]`, candidates `[1,0]` and `[8,0]` tie in cosine. Their Euclidean distances are 0 and 7. Day 04 breaks equal scores by ID and delegates metric calculations to Day 03. For n rows of d dimensions and k requested results, scoring is O(nd) and bounded-heap ranking is O(n log k) in the general case. The current CSV loader materializes the input.
