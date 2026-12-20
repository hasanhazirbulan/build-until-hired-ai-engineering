# Implementation — ToolPilot

1. Run each registry handler directly with a valid argument object. Observe revenue in integer cents, numeric statistics and cited evidence.
2. Inspect schemas() to see what the planner learns about each tool.
3. Run a mixed question using semicolons and verify ordering. Try four routed requests; the Plan limit should reject the batch.
4. Inject a mock planner that proposes shell; verify registry denies it without calling any existing handler.
5. Try a SQL report with report="DROP TABLE orders" and one with an unknown extra argument. Inspect the blocked trace.
6. Add a new read-only tool with a typed schema and tests. Give the planner a concise description and evaluate selection.

MVP: three allowlisted tools, deterministic and optional model plan, 3-call cap, parameterized read-only reports, trace and fixture. No memory, external connectors or free-form SQL.
