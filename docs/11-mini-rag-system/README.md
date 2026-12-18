# Day 11 · SourceLens

**Ask your documents. Verify every answer.** SourceLens is a local document Q&A app. It retrieves relevant passages, returns verbatim evidence with filename and location, and reports when the evidence score is too low to answer.

## Project retrospective

**Problem.** Document Q&A is risky when a fluent answer cannot be traced back to supporting text.

**Engineering decision & trade-off.** Start with exact quote validation and deterministic retrieval, add optional semantic search, and abstain below the evidence threshold rather than invent a source.

**What changed / evidence.** The fixture demonstrates a 30-day returns answer with a source and abstention on an unrelated question. The README documents 34 tests and a five-question evaluation fixture.

**What I would do differently today.** Expand the independent query set to paraphrases, contradictory documents and malicious content; benchmark recall and abstention by threshold, and evaluate optional models separately.


## Demo

![SourceLens API demo showing document indexing, a cited answer, and an unsupported question](demo.gif)

The GIF replays responses from the local FastAPI app. It indexes three sample policies, answers a question with a quote from `returns.txt`, and abstains on a question outside those policies.

## What I built

- A local Streamlit workspace for querying TXT, Markdown, and optional text-based PDFs.
- A FastAPI service with document ingestion, a persistent SQLite index, and typed citation responses.
- Two retrieval modes. The deterministic token baseline runs offline, and MiniLM adds semantic retrieval as an optional mode.
- A citation check that verifies every selected quote against the indexed passage, plus an explicit abstention when supporting evidence is missing.
- A reproducible evaluation fixture and 34 automated tests covering ingestion, ranking, quote validation, the API, and the Streamlit demo.

## What changed from Day 04

| Day 04 | Day 11 |
| --- | --- |
| Rank vectors or a fixed set of banking documents. | Index uploaded documents as overlapping chunks with source locations. |
| Return ranked matches and similarity scores. | Return an answer assembled from verified quotes, or report insufficient evidence. |
| Evaluate retrieval against expected documents. | Check retrieval hits, citation accuracy, and abstention on the same fixture. |

## Run the project

From the repository root, use Python 3.12 and install the base dependencies.

```bash
python3 -m venv .venv-sourcelens
source .venv-sourcelens/bin/activate
python -m pip install -r requirements-sourcelens.txt
python -m streamlit run apps/sourcelens/app.py
```

Keep **Use sample policies** selected and click **Ask documents**. Then try a question about the warranty or enter an unrelated question. Upload several TXT or Markdown files to try your own corpus. Switch off the sample policies if you want retrieval to use only your files.

## Worked example

| Question | Observed response | Evidence |
| --- | --- | --- |
| How many days for eligible returns? | Eligible products may be returned within 30 days of delivery. | `returns.txt`, chunk 1 |
| Is accidental damage excluded? | The standard warranty excludes accidental damage. | `warranty.txt`, chunk 1 |
| What is the temperature on Mars? | Insufficient supporting evidence. | No citation |

![Offline evaluation of the five bundled questions](evaluation.svg)

The bar counts come from the bundled fixture and offline embedding mode. Reproduce them with `python -m examples.rag.evaluate`. The fixture has three answerable questions and two unsupported questions. These scores describe the sample only.

## Architecture

```mermaid
flowchart LR
    Files["Upload documents"] --> Index["Chunk, embed, and index"]
    Question["Ask a question"] --> Rank["Rank by cosine similarity"]
    Index --> Rank
    Rank --> Evidence["Validate exact source quotes"]
    Evidence --> Result["Cited answer or abstention"]
```

The index stores document metadata, page or chunk locations, text, and vectors in SQLite. Exact ranking reuses the repository's cosine implementation. The offline mode uses deterministic token vectors and extracts the best matching sentence. Ollama can select quotes from several retrieved chunks. SourceLens verifies each quote against the corresponding chunk before returning it.

## Optional semantic retrieval and PDFs

```bash
python -m pip install -r requirements-sourcelens-models.txt
ollama pull qwen2.5:3b
```

Start Ollama locally, then enter the model name in the app. Select **MiniLM semantic search** to use sentence embeddings. MiniLM downloads its weights on first use. Text-based PDFs preserve page numbers. Scanned pages require text extraction before upload. The Streamlit app rebuilds its in-memory index from the currently selected documents so previous uploads cannot appear in a new answer.

## API and tests

```bash
python -m uvicorn ai_engineering.rag.api:app
python -m pytest tests/rag -q
python -m examples.rag.evaluate
```

Run the server in one terminal and the test and evaluation commands in another.

The API uses the offline extractor by default and stores its index in `sourcelens.sqlite3` or the path set in `SOURCELENS_DB`. Use [the local API docs](http://127.0.0.1:8000/docs) to send TXT or Markdown as JSON to `POST /documents`, then query `POST /ask`. The local deployment keeps the API and model on the same machine.

```bash
curl -s http://127.0.0.1:8000/documents -H 'Content-Type: application/json' \
  -d '{"filename":"returns.txt","text":"Eligible products may be returned within 30 days."}'
curl -s http://127.0.0.1:8000/ask -H 'Content-Type: application/json' \
  -d '{"question":"How many days for eligible returns?"}'
```

Exact quotations establish provenance. A matching quote can still be irrelevant to the question, especially for queries that share only a few terms with a source. Similarity is a ranking score. See [testing and limitations](TESTING.md).

## What I would improve next

| Improvement | How I would measure it |
| --- | --- |
| Add paraphrases and hard negatives with shared vocabulary. | Compare citation accuracy and unsupported-question abstention on a held-out set. |
| Compare MiniLM with the offline baseline, including Turkish and English questions. | Report Recall@4 and query latency separately for each language. |
| Add scanned PDF support with OCR and page references. | Measure extracted-text accuracy and verify that citation page numbers match the originals. |
| Reuse the Streamlit index when the selected documents stay the same. | Measure how much faster the second question runs and verify that removed files stop appearing in results. |

## Study path

| Stage | Materials |
| --- | --- |
| Understand | [Theory and research](THEORY.md) · [Architecture](ARCHITECTURE.md) |
| Practice | [Workbook](WORKBOOK.md) · [Exercises and solutions](EXERCISES.md) |
| Review | [Testing](TESTING.md) · [Interview and assessment](INTERVIEW.md) |
