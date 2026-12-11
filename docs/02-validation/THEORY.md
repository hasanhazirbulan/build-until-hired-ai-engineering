# Day 2 · Theory

Profiling describes what exists. A contract defines what future records must satisfy. Validation checks start with the schema definition, then headers, then values.

Type conversion happens before value rules. Integer IDs `01` and `1` become the same integer, so their second appearance produces a uniqueness issue. A cell that fails conversion has no typed value to compare against bounds or an allowlist.

Optional blank values bypass cell rules. A missing required header produces one header issue with `row: null`. Record numbers start at 1 for data rows regardless of how many physical lines a quoted field occupies.

[Back to Day 2](README.md)
