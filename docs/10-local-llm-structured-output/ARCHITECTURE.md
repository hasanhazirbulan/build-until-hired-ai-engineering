# Architecture — Formless

```mermaid
sequenceDiagram
    participant CLI
    participant Engine
    participant Backend
    participant Validator
    CLI->>Engine: input text
    Engine->>Backend: system instruction + text + schema
    Backend-->>Engine: raw JSON
    Engine->>Validator: parse and check exact values
    alt valid and grounded
        Validator-->>CLI: typed report
    else invalid
        Validator-->>Engine: bounded feedback
        Engine->>Backend: retry if budget remains
    end
```

- local_model.py: fixed localhost endpoint, bounded input/output and timeout.
- formless/engine.py: contract and workflow independent of CLI.
- formless/__main__.py: CLI, file size and exit status.
- examples/formless: synthetic fixture and independent expected labels.
- tests/formless: stubs isolate deterministic behavior from model variability.

Trust boundary: raw user text and model output are not trusted; only validated records leave the engine. No persistence or external action is enabled.
