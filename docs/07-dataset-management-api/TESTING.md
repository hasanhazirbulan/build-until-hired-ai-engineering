# Testing

```bash
python -m unittest discover -s tests -v
python -m pytest tests/api -q
```

Legacy unittest discovery passed 23 tests locally. The API suite defines 31 cases across 20 test functions by counting parameterized inputs, with each test using pytest's temporary storage. Local dependency installation failed at PyPI DNS resolution. The [GitHub Actions run](https://github.com/hasanhazirbulan/build-until-hired-ai-engineering/actions/runs/49298126543) passed all 31 API cases on Python 3.12 in 1.03 seconds. It emitted one Starlette TestClient deprecation warning for its `httpx` adapter. All 23 legacy tests also passed on each of Python 3.10, 3.12, and 3.14.

| Contract | Examples |
| --- | --- |
| Creation and retrieval | Multipart response, Location, safe filename, bytes, metadata |
| Lists and deletion | Empty list, page ordering, limit rejection, deletion and cleanup |
| Input errors | Empty CSV, duplicate headers, ragged rows, malformed quotes, invalid UTF-8, unsupported extensions and 5 MB |
| Analysis | Target profile, missing target, valid and invalid data contracts, both metrics and invalid queries |
| Lifecycle | Reopen with the same database and CSV directory, then profile the stored dataset |

For a manual smoke test, upload `examples/vectors.csv`, restart the app with the same storage directory, read the profile using the UUID, and delete it. Verify a second GET returns 404.
