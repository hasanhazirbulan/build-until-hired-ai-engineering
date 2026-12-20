# Architecture — ToolPilot

```mermaid
sequenceDiagram
    participant User
    participant Planner
    participant Registry
    participant Tool
    User->>Planner: question
    Planner-->>Registry: bounded plan
    loop up to 3 calls
        Registry->>Registry: check name and arguments
        alt permitted
            Registry->>Tool: validated arguments
            Tool-->>Registry: result
        else blocked
            Registry->>Registry: safe diagnostic
        end
    end
    Registry-->>User: ordered execution trace
```

- agent.py: Plan, ToolCall, offline routing and optional local model adapter.
- registry.py: Pydantic argument models, read-only tool handlers and sanitized errors.
- local_model.py: shared Day 10 inference boundary.
- InsightLab database seeded from deterministic records; SourceLens indexes only bundled local documents.
- No shell, network tool or user-specified file path.

The trace is a list of observable actions, not private model reasoning. A tool may successfully return insufficient_evidence. Distinguish invocation success from answer success.
