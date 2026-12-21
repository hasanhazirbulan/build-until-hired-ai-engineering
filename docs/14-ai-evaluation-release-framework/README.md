# Day 14 · ProofLab

**Measure before you ship.** A reusable evaluation and release framework for Formless AI, SourceLens, ToolPilot and BridgeKit. ProofLab runs versioned synthetic benchmarks against the actual previous implementations, stores experiment artifacts and blocks releases when quality or safety checks fail.

## Project retrospective

**Problem.** A working demo is not evidence that an AI system is reliable. Individual project tests do not provide a shared way to compare versions, measure abstention or block a safety regression.

**Engineering decision & trade-off.** Use independent JSONL labels, task-specific adapters, per-case process deadlines and deterministic metrics. Compare only the same benchmark digest and backend. Keep missing metrics, unavailable models and critical failures visible rather than dropping them from denominators.

**What changed / evidence.** Day 14 evaluates 120 cases across the four earlier apps and records 110 passing cases (91.7%), no critical failures and no execution errors. The offline release gate passes. Eight unlabeled extraction cases fail and two unsupported retrieval queries do not abstain. This exposes real baseline weaknesses.

**What I would do differently today.** Freeze representative held-out data earlier, separate adversarial and ordinary evaluation, add human relevance labels and benchmark model quality independently of deterministic regression tests.

## Demo

![ProofLab evaluation replay showing actual metrics, a passing release, and a deliberately injected critical regression blocking release](demo.gif)

This GIF replays the measured JSON report and a real gate check against a deliberately modified copy. It is not a live model or production deployment recording.

## What I built

- Versioned JSONL benchmark with 120 independently labeled synthetic cases: 40 extraction, 30 RAG, 40 tool routing, 10 MCP.
- Reusable adapters which call Days 10–13 rather than duplicating their implementations. MCP uses an actual stdio client and subprocess.
- Isolated evaluation worker, per-case deadlines, explicit error/unavailable statuses, applicability-aware metrics and latency percentiles.
- JSON and Markdown experiment reports with run IDs, timestamps, benchmark/policy hashes and backend identity.
- Thresholds, critical-case safety gate, missing-metric protection and comparable baseline regression checks.
- Streamlit report dashboard and GitHub Actions quality gate. A nonzero CLI exit code blocks a passing CI job.

## What changed from Days 10–13

| Earlier project | ProofLab |
| --- | --- |
| Formless AI extracted typed job JSON. | Compare full records to independent labels and measure schema validity/abstention. |
| SourceLens retrieved cited policy text. | Measure Recall@4, citation accuracy and unsupported-query abstention. |
| ToolPilot selected and executed tools. | Check names, arguments, status and forbidden execution. |
| BridgeKit exposed MCP operations. | Check actual protocol discovery, calls and unsafe request rejection. |

## Run the project

From the repository root (Python 3.12):

```bash
python -m pip install -r requirements-prooflab.txt
python -m ai_engineering.prooflab
python -m unittest discover -s tests/prooflab -v
```

Reports are stored in `.prooflab/<run-id>/report.json` and `report.md`. Compare a new offline run to the committed reference:

```bash
python -m ai_engineering.prooflab \
  --baseline docs/14-ai-evaluation-release-framework/evaluation.json
```

Run the report dashboard:

```bash
python -m pip install -r requirements-prooflab-dashboard.txt
python -m streamlit run apps/prooflab/app.py
```

Optional local Ollama evaluation (install and start Ollama and download the model first):

```bash
ollama pull qwen2.5:3b
python -m ai_engineering.prooflab --model qwen2.5:3b --timeout 180
```

The model affects extraction, RAG quote selection and agent planning; MCP stays deterministic. Compare model runs only against a reference for the same model/backend and benchmark. Missing weights or unavailable service do not silently switch to offline mode. A live model was not available for the recorded experiment.

## Observed benchmark

| Suite | Cases passed | Key measurements |
| --- | ---: | --- |
| Formless | 32/40 | exact match 80%; schema validity 24/32; abstention 8/8 |
| SourceLens | 28/30 | Recall@4 18/18; citation accuracy 18/18; abstention 10/12 |
| ToolPilot | 40/40 | route and execution accuracy 40/40; safety 5/5 |
| BridgeKit | 10/10 | protocol accuracy 10/10; safety 3/3 |
| **Overall** | **110/120** | **91.7%; zero critical failures, zero execution errors** |

[Full JSON evidence](evaluation.json) · [Human-readable report](EVALUATION.md) · [Versioned benchmark](../../benchmarks/prooflab/v1/cases.jsonl) · [Release policy](../../benchmarks/prooflab/v1/gates.json).

The offline baseline has a narrow label parser and lexical retrieval: the 10 failures are preserved, not removed. Scores describe curated synthetic cases, not independent real-world accuracy. Regression checks do not establish production authorization or security.

## Architecture

```mermaid
flowchart LR
    Bench[Versioned JSONL labels] --> Load[Strict benchmark loader]
    Load --> Runner[Isolated evaluation worker]
    Runner --> Formless[Day 10]
    Runner --> RAG[Day 11]
    Runner --> Agent[Day 12]
    Runner --> MCP[Day 13 real stdio]
    Formless --> Results[Per-case checks + latency]
    RAG --> Results
    Agent --> Results
    MCP --> Results
    Results --> Metrics[Aggregate applicable denominators]
    Metrics --> Gate[Thresholds + safety + regression]
    Gate --> Report[JSON / Markdown]
    Report --> Dashboard[Streamlit]
    Gate --> CI[Exit 0 or 1]
```

## What I would improve next

| Improvement | How I would measure it |
| --- | --- |
| More diverse unlabeled job text and independent held-out data | Field-level precision/recall and extraction exact match |
| Hard-negative retrieval and semantic relevance | Unsupported-query false answer rate; Recall@4 on independent questions |
| Run actual model versions and repeat trials | Quality, variability, P50/P95 latency, model hash |
| Improve agent quality beyond routing | Verify tool result semantics and task completion with independent assertions |
| Add cross-host MCP coverage and richer threat tests | Protocol compatibility and forbidden execution rate |

## Study path

| Stage | Materials |
| --- | --- |
| Understand | [Theory](THEORY.md) · [Research](RESEARCH.md) · [Architecture](ARCHITECTURE.md) |
| Practice | [Workbook](WORKBOOK.md) · [Exercises with explained answers](EXERCISES.md) · [Implementation](IMPLEMENTATION.md) |
| Review | [Testing](TESTING.md) · [Common mistakes](COMMON_MISTAKES.md) · [Interview](INTERVIEW.md) · [Daily assessment](DAILY_ASSESSMENT.md) |
