# Interview — Questions and model answers

**Q: How is a tool agent different from a chatbot?** It proposes calls to external capabilities; the app executes them and returns observable evidence.

**Q: Where do you enforce authorization?** In the registry and execution boundary, independent of instructions sent to the model. A schema alone is not authorization.

**Q: How do you prevent generated SQL injection?** Never execute arbitrary model SQL here. Restrict to named statements, bound values and a query-only database.

**Q: What is multi-step orchestration?** Several coordinated tool calls. A bounded batch is simpler than a feedback loop or multiple agents; call that distinction out.

**Q: How would you evaluate an agent?** Compare expected routes and arguments, task success, policy violations, tool errors, step count and latency on held-out cases.

**CV practice:** Explain typed execution and guardrails with the actual fixture. Do not claim production banking integration, LangGraph or multi-agent deployment.
