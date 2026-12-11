# Day 2 · Testing guide

Run `python3 -m unittest discover -s tests -p test_projects.py -v`. Existing cases cover valid and invalid data, optional values, header violations, nonfinite input, invalid schema rules, and CLI exit codes.

Run the README's validation commands. Expect 0 and 1 respectively. Use an invalid schema file such as one with an empty `columns` object and expect exit code 2 with an error on stderr.

[Back to Day 2](README.md)
