# Day 10 · Formless AI

**Turn messy text into usable data.** A local structured-output pipeline extracts job-posting information into validated JSON. It is a useful first step for a job tracker, search index, or CV-matching pipeline.

## Project retrospective

**Problem.** Free-text vacancies do not share a schema, and fluent model output can contain fabricated fields or invalid JSON.

**Engineering decision & trade-off.** Keep the model behind an interface, send its JSON Schema to local Ollama, then perform strict Pydantic validation and a literal source check. An offline label-based baseline makes regression tests reproducible but is intentionally less flexible than an LLM.

**What changed / evidence.** The bundled baseline matches all four expected fixtures (three structured results and one rejection); 18 automated tests test validation, retry, missing values, and the local model request contract. A live Ollama model was not available for this verification.

**What I would do differently today.** Create a held-out, manually annotated set of unlabeled real-style vacancies first; compare field accuracy, latency, resource use and hallucination rates across actual models before claiming a model-quality improvement.

## Demo

![Formless AI: actual extraction, missing fields, and unsupported text rejection](demo.gif)

This GIF replays real offline execution results. It is not a recording of an LLM or a simulated success screen.

## What I built

- A strict six-field job schema (title, company, location, employment type, experience, skills).
- Optional local Ollama structured inference over HTTP with JSON Schema, low temperature and bounded timeout.
- An offline label parser, source-value checking, a maximum of three attempts and explicit failure states.
- CLI, labeled fixture, evaluation command, and regression tests. No paid API, API key, or private vacancy data required.

## What changed from Day 02 and Day 09

| Earlier work | Day 10 |
| --- | --- |
| Data contract validates CSV columns. | A typed contract validates untrusted model output. |
| Structured data is queried by SQL. | Free text is converted into a potential input to SQL. |
| Rules detect incorrect data types. | Schema and grounding checks reject invented fields or malformed responses. |

## Run the project

From repository root, using Python 3.12:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-formless.txt
python -m ai_engineering.formless examples/formless/01.txt
python -m examples.formless.evaluate
python -m unittest discover -s tests/formless -v
```

Optional local inference: install [Ollama](https://ollama.com/), start the service, and download a model that supports structured output, for example:

```bash
ollama pull qwen2.5:3b
python -m ai_engineering.formless examples/formless/01.txt --model qwen2.5:3b
python -m examples.formless.evaluate --model qwen2.5:3b
```

The last two commands require local model weights and a running service on localhost:11434. An unavailable model is reported explicitly, not silently replaced by the baseline.

## Worked example

| Input | Observed result |
| --- | --- |
| Labeled Junior AI Engineer vacancy | Title, Example Labs, Izmir, Full-time, 0–2 years, Python/SQL/RAG |
| Backend vacancy without experience or location | Null values, not guesses |
| Newsletter with no vacancy | invalid_output, no posting, bounded attempts |

See [evaluation results](evaluation.json). Exact record match measures the bundled fixture only; it does not measure performance on real-world text.

## Architecture

```mermaid
flowchart LR
    Text[Untrusted vacancy] --> Backend[Offline parser or local Ollama]
    Schema[JSON Schema] --> Backend
    Backend --> Validate[Strict Pydantic]
    Validate --> Ground[Literal evidence check]
    Ground -->|valid| Json[Typed record]
    Ground -->|failure| Retry[Bounded repair]
    Validate -->|failure| Retry
    Retry -->|budget exhausted| Reject[Explicit failure]
    Retry -->|budget remains| Backend
```

## What I would improve next

| Improvement | How I would measure it |
| --- | --- |
| Extract unlabeled text with actual models | Per-field exact match/F1 on held-out examples |
| Guard against unsupported attribution | Human-reviewed evidence spans and false acceptance rate |
| Add a batch review UI and export | Error recovery, review time and throughput |
| Compare a rule baseline with two models | Latency, memory and accuracy on the same corpus |

## Study path

| Stage | Materials |
| --- | --- |
| Understand | [Theory](THEORY.md) · [Research](RESEARCH.md) · [Architecture](ARCHITECTURE.md) |
| Practice | [Workbook](WORKBOOK.md) · [Exercises with explained answers](EXERCISES.md) · [Implementation](IMPLEMENTATION.md) |
| Review | [Testing](TESTING.md) · [Common mistakes](COMMON_MISTAKES.md) · [Interview](INTERVIEW.md) · [Daily assessment](DAILY_ASSESSMENT.md) |
