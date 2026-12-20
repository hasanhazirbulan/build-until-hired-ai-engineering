# Research — Tool selection and safety

1. [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling) — compare native tool requests with schema-constrained plan JSON. **Question:** Who executes a function? **Answer:** The application, not the language model.
2. [Pydantic strict validation](https://docs.pydantic.dev/latest/concepts/strict_mode/) — inspect generated argument schemas. **Question:** Does a schema confer permission? **Answer:** No; it describes shape, while the application decides capabilities.
3. [Python sqlite3](https://docs.python.org/3/library/sqlite3.html) — examine placeholder binding. **Question:** Why not substitute SQL text manually? **Answer:** Bound values avoid mixing data and SQL syntax; named reports additionally restrict executable statements.
4. Read [Day 11](../11-mini-rag-system/README.md) for citations and abstention. **Question:** Is retrieval output a command? **Answer:** No; tool output is untrusted context for the host.

Explore how native tool calling might replace the Day 10 structured JSON adapter without removing the registry.
