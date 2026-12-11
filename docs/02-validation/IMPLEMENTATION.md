# Day 2 · Implementation walkthrough

1. Inspect [the example schema](../../examples/customers.schema.json) and set the contract for each column.
2. Follow [validation.py](../../ai_engineering/validation.py) from schema checks to header rules.
3. Trace invalid data row 2. The ID becomes a duplicate of 1 and the age is below 18.
4. Run the invalid sample and group errors by code. The grouped output should match the README chart.

[Back to Day 2](README.md)
