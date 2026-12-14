# Future agent tool contracts

These proposed tools can wrap the existing HTTP API or invoke the same injected service. Both are read-only with respect to dataset storage and require no LLM provider.

| Tool | Input | Output | HTTP mapping |
| --- | --- | --- | --- |
| `profile_dataset` | Required UUID `dataset_id`; optional string `target` | `Profile` with row count, column profiles, duplicates and optional label distribution | GET /datasets/{id}/profile |
| `validate_dataset` | Required UUID `dataset_id` and Day 02 `contract` | `ValidationReport` with `valid`, `row_count`, and typed issues | POST /datasets/{id}/validate |

Expose stable tool errors for unknown IDs and invalid arguments. A validation report with `valid: false` is an ordinary tool result. Document that issue rows are one-based data records, and a null row identifies a column-level issue. Reject unknown arguments and impose result limits before exposing the tools to an agent. Preserve original datasets and redact labels when a deployment policy treats them as sensitive. Pass opaque dataset IDs through the tool boundary and resolve paths inside the service.
