# Day 07 · Dataset Management API

Upload a CSV once, then profile its columns, test a data contract, or rank its numeric rows through an HTTP API. SQLite stores metadata and the local filesystem stores CSV bytes. The original Day 01–04 CLI remains available.

## Run locally

From the repository root with Python 3.10 or newer:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m uvicorn ai_engineering.api.main:app
```

Open [interactive OpenAPI docs](http://127.0.0.1:8000/docs). Set `DATASET_API_STORAGE` before starting the server to change the default `.dataset-api/` directory. Run one worker against that directory.

| Method | Route | Success | Purpose |
| --- | --- | --- | --- |
| GET | /health | 200 | Process liveness |
| POST | /datasets | 201 | Upload multipart field `file` |
| GET | /datasets | 200 | Page metadata with `limit` and `offset` |
| GET | /datasets/{id} | 200 | Retrieve metadata |
| GET | /datasets/{id}/profile | 200 | Profile columns and optional `target` |
| POST | /datasets/{id}/validate | 200 | Evaluate a Day 02 JSON contract |
| POST | /datasets/{id}/search | 200 | Rank rows in a vector CSV |
| DELETE | /datasets/{id} | 204 | Delete CSV and metadata |

```bash
curl -i -F file=@examples/vectors.csv http://127.0.0.1:8000/datasets
# Copy the UUID from the response into ID before running these commands.
curl "http://127.0.0.1:8000/datasets/${ID}/profile?target=id"
curl -H 'Content-Type: application/json' \
  -d '{"query":[1,0],"k":2,"metric":"cosine"}' \
  "http://127.0.0.1:8000/datasets/${ID}/search"
curl -H 'Content-Type: application/json' \
  -d @examples/customers.schema.json \
  "http://127.0.0.1:8000/datasets/${CUSTOMERS_ID}/validate"
```

The upload response includes `id`, `filename`, `size_bytes`, `row_count`, `column_count`, and `created_at`, plus a `Location` header. A failed data rule returns a report such as `{"valid":false,"row_count":1,"errors":[{"row":1,"column":"age","code":"min"}]}`. A missing UUID returns `404 {"detail":"Dataset not found."}`.

## Study path

[Theory](THEORY.md) · [Research](RESEARCH.md) · [Architecture](ARCHITECTURE.md) · [Implementation](IMPLEMENTATION.md) · [Testing](TESTING.md) · [Exercises](EXERCISES.md) · [Solutions](SOLUTIONS.md) · [Interview](INTERVIEW.md) · [Common mistakes](COMMON_MISTAKES.md) · [Weekly assessment](WEEKLY_ASSESSMENT.md) · [Agent tool contracts](TOOLS.md)
