# Day 07 · Dataset Management API

Upload a CSV once, then profile its columns, test a data contract, or rank its numeric rows through an HTTP API. SQLite stores metadata and the local filesystem stores CSV bytes. The original Day 01–04 CLI remains available.

## Project retrospective

**Problem.** Re-uploading the same CSV for each data operation wastes effort and makes workflows harder to automate.

**Engineering decision & trade-off.** Store metadata in SQLite and bytes locally; expose existing utilities through typed HTTP routes instead of duplicating algorithms.

**What changed / evidence.** A returned UUID enables profiling, contract checks and vector search on the same upload. The documented routes also support pagination and deletion.

**What I would do differently today.** Add authentication, explicit storage recovery and multi-worker consistency tests before supporting larger or concurrent uploads.


## Follow a dataset through the API

```mermaid
sequenceDiagram
    participant Client
    participant API as Dataset API
    participant Files as CSV storage
    participant DB as SQLite
    Client->>API: POST /datasets with a CSV
    API->>Files: Stage and publish validated CSV
    API->>DB: Store dataset metadata
    API-->>Client: 201 and Location
    Client->>API: GET dataset profile
    API->>Files: Read stored CSV
    API-->>Client: 200 and column profile
```

Upload produces a dataset ID. Use that ID to profile one CSV, check its contract, or search its vectors without uploading the same file again. See the [storage architecture](ARCHITECTURE.md) for cleanup and consistency details.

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
# Set ID to the UUID returned for vectors.csv.
curl "http://127.0.0.1:8000/datasets/${ID}/profile?target=id"
curl -H 'Content-Type: application/json' \
  -d '{"query":[1,0],"k":2,"metric":"cosine"}' \
  "http://127.0.0.1:8000/datasets/${ID}/search"
curl -i -F file=@examples/customers.csv http://127.0.0.1:8000/datasets
# Set CUSTOMERS_ID to the UUID returned for customers.csv.
curl -H 'Content-Type: application/json' \
  -d @examples/customers.schema.json \
  "http://127.0.0.1:8000/datasets/${CUSTOMERS_ID}/validate"
```

The upload response includes `id`, `filename`, `size_bytes`, `row_count`, `column_count`, and `created_at`, plus a `Location` header. A failed data rule returns a report such as `{"valid":false,"row_count":1,"errors":[{"row":1,"column":"age","code":"min"}]}`. A missing UUID returns `404 {"detail":"Dataset not found."}`.

## Study path

| Stage | Reading |
| --- | --- |
| Plan and understand | [Workbook](WORKBOOK.md), [Theory](THEORY.md), [Research](RESEARCH.md) |
| Trace the implementation | [Architecture](ARCHITECTURE.md), [Implementation](IMPLEMENTATION.md), [Testing](TESTING.md) |
| Practice | [Exercises](EXERCISES.md), [Solutions](SOLUTIONS.md), [Common mistakes](COMMON_MISTAKES.md) |
| Assess and explain | [Daily assessment](DAILY_ASSESSMENT.md), [Weekly assessment](WEEKLY_ASSESSMENT.md), [Interview](INTERVIEW.md) |
| Explore the extension | [Proposed agent tool contracts](TOOLS.md) |
