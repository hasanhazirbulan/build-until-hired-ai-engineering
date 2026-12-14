# Day 06 · Worked solutions

1. Exact equality fails because floating-point arithmetic rounds the sum. Use `Case('sum', lambda: 0.1 + 0.2, 0.3, close)` for a tolerant check.
2. The outcome fails and reports the expected exception and the returned value.
3. Load the fixture schema and use a callable returning `validate_csv(path, schema)['valid']` with expected value `True`.
4. Check stable properties such as required fields or a range of acceptable values. Use repeatable fixtures or an injected fake for model-independent logic.

[Back to Day 06](README.md)
