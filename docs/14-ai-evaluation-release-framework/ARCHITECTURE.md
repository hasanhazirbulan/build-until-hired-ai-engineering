# Architecture

```mermaid
sequenceDiagram
    participant CLI
    participant Worker
    participant Adapter
    participant Project
    CLI->>Worker: case + deadline
    Worker->>Adapter: invoke relevant suite
    Adapter->>Project: actual project call
    Project-->>Adapter: output
    Adapter-->>Worker: checks + observed evidence
    Worker-->>CLI: result, or timeout/error
    CLI->>CLI: aggregate; apply release policy
    CLI-->>CLI: persist experiment reports
```

- benchmark.py: strict versioned case models, counts, digest and applicability.
- adapters.py: independent expected-versus-observed checks for the four projects.
- runner.py: one spawned worker reused until timeout/disconnection; bounded cleanup and per-case timing.
- gates.py: numerator/denominator aggregation, threshold/critical/coverage/regression decisions.
- reporting.py: unique experiment folders and Markdown output.
- apps/prooflab/app.py: read-only report explorer.
- benchmarks/prooflab/v1: source-controlled labels and policy.

A timeout records false checks instead of discarding a failing row. The current system uses trusted, synthetic benchmark fixtures and local code. Process isolation is for reliability, not an untrusted-code sandbox.
