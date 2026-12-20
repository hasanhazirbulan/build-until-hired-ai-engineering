# Theory — Tool-calling AI agents

An agent can decide to call a tool rather than generate the answer directly. The model or rule router proposes a name and arguments. The application validates them, invokes a real function and returns evidence. The planner is not the security boundary.

| Component | Responsibility |
| --- | --- |
| Planner | Select a small set of tools using schemas |
| Registry | Map allowlisted names to fixed callables |
| Validation | Enforce argument types, bounds and allowed values |
| Executor | Execute read-only capabilities, isolate failures |
| Trace | Preserve result, status and order |

Function calling is different from asking an LLM to write executable Python or SQL. ToolPilot uses predefined named SQL queries and SQLite query_only after fixture creation, rather than arbitrary generated statements. The four report options are a capability model, not a general SQL parser.

A multi-tool batch is not an autonomous multi-agent system. ToolPilot does not iterate on tool responses, retain memory or produce a synthesized chat answer. Its goal is to make the execution contract understand­able and testable before adding complexity.
