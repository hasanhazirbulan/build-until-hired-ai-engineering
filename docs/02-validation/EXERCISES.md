# Day 2 exercises

1. Run the invalid fixture and account for every issue by column and data row. Identify why row 3 has no income error.
2. Create a schema with a required boolean `active`. Validate `TRUE`, `0`, and a blank cell in separate records with an ID field.
3. Design a range check for an optional `score` field running from 0 to 1 inclusive. Test both boundaries, a blank value, and a value just above 1.
4. Design a composite unique rule for `customer_id` plus `invoice_id`. Decide when a row should contribute a key and where the duplicate should be reported.
