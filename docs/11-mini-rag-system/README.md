# Day 11 · SourceLens

**Ask your documents. Verify every answer.** SourceLens is a local document Q&A app. It retrieves relevant passages, returns verbatim evidence with filename and location, and reports when the evidence score is too low to answer.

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

## Study path

| Stage | Materials |
| --- | --- |
| Understand | [Theory and research](THEORY.md) · [Architecture](ARCHITECTURE.md) |
| Practice | [Workbook](WORKBOOK.md) · [Exercises and solutions](EXERCISES.md) |
| Review | [Testing](TESTING.md) · [Interview and assessment](INTERVIEW.md) |
