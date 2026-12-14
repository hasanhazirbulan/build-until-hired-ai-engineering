# Day 07 · Workbook

Budget 4–5 hours. Start with a small CSV and follow its UUID through storage, analysis, and deletion. Connect the HTTP routes to the profiling, validation, and ranking logic from Days 01–04.

| Stage | Time | Evidence to collect |
| --- | --- | --- |
| Run the API | 45 min | An upload returning 201, a Location header, and metadata retrieved through that URL |
| Trace analysis | 60 min | A profile with one missing income and a validation failure represented by HTTP 200 with issues |
| Verify storage and search | 75 min | Cosine and Euclidean rankings plus a dataset that remains available after a restart |
| Test and review | 60–120 min | Integration test results and the completed daily assessment |

## Acceptance checklist

- [ ] Upload and retrieve metadata, then list with two different offsets.
- [ ] Predict a contract violation and confirm its row and rule in the response.
- [ ] Explain why the first result changes between both search metrics for the vector fixture.
- [ ] Restart the API with the same storage path and retrieve the original dataset.
- [ ] Delete it and confirm the API returns 404 for the old ID.

**CV bullet:** Built a FastAPI dataset management service with SQLite metadata, CSV storage, schema validation, and exact vector search.

**Stretch exercise:** Design a restart reconciliation rule for a CSV that has a storage path but no metadata row. Explain how you would avoid deleting a valid upload.

[Quickstart](README.md) · [Testing guide](TESTING.md) · [Daily assessment](DAILY_ASSESSMENT.md)
