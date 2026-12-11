# Day 1 · Testing guide

Run `python3 -m unittest discover -s tests -p test_projects.py -v`. The inspector cases cover the sample, repeated rows, header-only data, an unknown target, malformed CSV, and a quoted delimiter with a UTF-8 BOM.

For a manual check, inspect `examples/customers.csv` with `--target churn`. Expect 4 records and a `yes` fraction of 0.25. Change the target argument to a missing name and expect exit code 2.

[Back to Day 1](README.md)
