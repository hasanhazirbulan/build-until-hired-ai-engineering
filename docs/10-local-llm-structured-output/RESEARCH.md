# Research — Structured output

1. [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) — inspect the JSON-schema format option. **Question:** Why send the schema if Pydantic validates afterward? **Answer:** constrained generation reduces invalid shapes; independent validation prevents malformed or unsupported output from entering storage.
2. [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/) — compare coercion and strict validation. **Question:** Should a string containing a list be accepted as a skill list? **Answer:** No; rejecting it makes the contract unambiguous.
3. [Python json](https://docs.python.org/3/library/json.html) — distinguish syntax and application semantics. **Question:** Can a syntactically valid JSON object be false? **Answer:** Yes; syntax only defines representation.

Practice: record one raw Ollama response and inspect the schema produced by JobPosting.model_json_schema(). If Ollama is unavailable, use a stub returning the wrong shape and document that you tested the boundary rather than model quality.
