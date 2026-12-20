# Theory — Structured local inference

A language model predicts tokens; it does not return a trustworthy Python object. JSON mode aims for syntactic JSON, while structured output additionally constrains output around a JSON Schema. Neither guarantees that the values are true. Application-side validation is a separate boundary.

| Layer | Example | Failure |
| --- | --- | --- |
| Generation | local Ollama emits JSON | unavailable model, truncated output |
| Parsing | model_validate_json | malformed syntax |
| Schema | required fields, strict types, no extras | skills is a string rather than a list |
| Grounding | compare values to original text | invented Berlin location |
| Semantics | human review or labeled span | source mentions Berlin as an excluded location |

Null means unknown, not zero or an empty string. The same typed contract is used for both model and baseline. Exact substrings lower the risk of invention but may reject valid normalization or accept misleading attribution. Treat notes in the source as untrusted, and never allow the extractor to execute actions.

A retry sends compact validation feedback and the original text. The retry budget bounds cost and latency. An unavailable backend is distinct from invalid model output.
