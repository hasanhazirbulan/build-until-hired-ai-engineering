# Day 2 explained solutions

1. ID uniqueness fails on rows 2 and 5. Age fails its minimum on row 2 and type check on row 3. Income falls below zero on rows 4 and 5. Churn fails the allowlist on row 3 and the required check on rows 4 and 5. Row 3 income is blank and optional.
2. Use `{"columns":{"id":{"type":"integer"},"active":{"type":"boolean","required":true}}}`. `TRUE` parses as true, `0` produces a type issue, and the blank produces a required issue. The explicit boolean vocabulary avoids silently treating arbitrary text as truthy.
3. Use `{"type":"number","min":0,"max":1}` for the score. Both endpoints pass because the checks use strict comparisons against the respective bounds. A blank skips checks and `1.01` produces `max`.
4. After parsing both fields, use the tuple of typed values as a key in a set. Skip records with a missing or unparseable key component to avoid misleading duplicate reports. Emit an issue for each repeated tuple after its first occurrence. Individual uniqueness would reject legitimate rows where a customer has multiple invoices.
