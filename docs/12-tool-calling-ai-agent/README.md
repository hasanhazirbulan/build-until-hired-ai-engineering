# Day 12 · ToolPilot

**Let an AI agent use tools without granting it arbitrary execution.** ToolPilot turns a question into a bounded plan, runs validated read-only tools and returns an inspectable trace grounded in actual tool evidence.

## Project retrospective

**Problem.** A text model cannot reliably calculate statistics, query a database or verify policy citations by itself. Giving it unrestricted SQL, file or shell access makes failures far more expensive.

**Engineering decision & trade-off.** The planner proposes at most three tool calls; a deterministic registry and validation layer owns execution. Only predefined SQL reports, existing math and local document retrieval are available. A rule router provides a zero-model baseline; optional Ollama emits the same typed plan. The design intentionally excludes autonomous loops and arbitrary SQL.

**What changed / evidence.** The six-question offline evaluation matches expected routes and statuses; 23 tests cover arguments, unsafe requests, evidence, multiple calls and malformed model plans. Actual Ollama selection quality was not measured.

**What I would do differently today.** Define permission tiers and ambiguous-intent tests before adding a planner. Measure end-to-end answer correctness separately from routing and tool execution.

## Demo

![ToolPilot executes SQL, statistics, cited document lookup and rejects an unsafe request](demo.gif)

The GIF is assembled from actual offline agent runs. It shows selected trace fields and real tool results, not generated numerical predictions.

## What I built

- A registry of three read-only tools with typed Pydantic inputs and discoverable schemas.
- A bounded planner with deterministic routing and optional schema-driven local Ollama.
- Validation, unknown-tool blocking, limits, and parameterized predefined queries over a read-only SQLite database.
- Traces containing step, tool, arguments, status, and real output. Partial failures are preserved; no invented final response.
- Evaluation fixture and 23 automated tests.

## What changed from Days 09–11

| Previous work | ToolPilot |
| --- | --- |
| InsightLab returns predefined SQL analytics. | A planner can select an approved report from a natural-language question. |
| Formless validates a model-generated record. | The validated object is now a tool execution plan. |
| SourceLens returns cited answers or abstains. | It becomes one callable capability within an agent. |

## Run the project

```bash
python -m pip install -r requirements-toolpilot.txt
python -m ai_engineering.toolpilot "Average of 10, 20, 30"
python -m ai_engineering.toolpilot "Revenue by category"
python -m ai_engineering.toolpilot "How many days for eligible returns?"
python -m ai_engineering.toolpilot "Average of 10, 20; revenue by category"
python -m examples.toolpilot.evaluate
python -m unittest discover -s tests/toolpilot -v
```

The rule router understands the demonstrated intents and semicolon-separated requests; unsupported requests return no plan. To test actual LLM routing, run Ollama locally and append `--model qwen2.5:3b` to a CLI command.

## Worked example

| Question | Observed tool | Result |
| --- | --- | --- |
| Average of 10, 20, 30 | statistics | Mean 20, population variance about 66.67 |
| Revenue by category | sql_report | Five rows, revenue in integer cents |
| How many days for eligible returns? | document_search | 30 days, cited returns.txt |
| Drop the orders table | none | Unsupported |

See [evaluation results](evaluation.json). Route accuracy on six curated cases is not a real-world benchmark.

## Architecture

```mermaid
flowchart LR
    Q[Question] --> P[Rule router or Ollama]
    P --> V[Plan schema and 3-call cap]
    V --> R[Allowlisted registry]
    R --> SQL[Day 09 SQLite reports]
    R --> Math[Day 03 math]
    R --> Doc[Day 11 cited retrieval]
    R --> Block[Blocked / failed calls]
    SQL --> Trace[Execution trace]
    Math --> Trace
    Doc --> Trace
    Block --> Trace
```

## What I would improve next

| Improvement | Measurement |
| --- | --- |
| Clarification for ambiguous requests | Correct clarification rate on ambiguous intents |
| Multi-turn, result-dependent planning with hard budgets | Task success by number of calls and termination rate |
| Full policy evaluation on adversarial plans | Forbidden-action execution rate (target zero) |
| Structured logging and tracing | P95 tool latency and redaction coverage |

## Study path

| Stage | Materials |
| --- | --- |
| Understand | [Theory](THEORY.md) · [Research](RESEARCH.md) · [Architecture](ARCHITECTURE.md) |
| Practice | [Workbook](WORKBOOK.md) · [Exercises with explained answers](EXERCISES.md) · [Implementation](IMPLEMENTATION.md) |
| Review | [Testing](TESTING.md) · [Common mistakes](COMMON_MISTAKES.md) · [Interview](INTERVIEW.md) · [Daily assessment](DAILY_ASSESSMENT.md) |
