# Common mistakes

| Mistake | Consequence | Correction |
| --- | --- | --- |
| Store CSV using its original name | Collisions and path traversal | Generate a UUID and keep the basename for display |
| Trust multipart MIME or declared size | Spoofed type and oversized payloads | Count bytes and parse CSV content |
| Return 422 for every validation violation | Consumers lose the domain report contract | Return a typed report for a completed evaluation |
| Put user values inside SQL text | Inputs can alter the query | Bind values to placeholders |
| Test persistence with two requests to one instance | Restart behavior remains untested | Reopen an app with the same temporary directory |
| Sort both metrics descending | Euclidean ranking favors distant rows | Reuse the established metric-specific order |
