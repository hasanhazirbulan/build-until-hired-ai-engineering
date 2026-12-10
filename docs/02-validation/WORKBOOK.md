# Day 2 workbook · Dataset Validation Engine

## Objective and timebox

In 4–5 hours, turn the Day 1 profile into a versioned JSON contract and a detector that reports contract violations before data enters feature preparation. Use the profile to propose constraints, then justify each one with domain assumptions. The observed age range alone cannot establish a valid age range for future records.

## Research questions

1. How do JSON types map to Python values? Inspect how decoder behavior and explicit type checks affect numeric and boolean rules. [Python JSON documentation](https://docs.python.org/3/library/json.html)
2. When should text be normalized before checking uniqueness? Compare integer IDs `01` and `1` with string identifiers that preserve leading zeros.
3. Why should malformed input and contract violations return different exit codes? Design the behavior of a training job that receives each code.
4. How can one test many invalid schema definitions while preserving the failing input in the output? Read about subtests and expected exceptions. [Python unittest documentation](https://docs.python.org/3/library/unittest.html)

## Implementation milestones

| Time | Build and verify |
| --- | --- |
| 45 min | Profile the customer data and write a contract with required IDs, minimum age, optional income, and allowed churn labels. |
| 60 min | Validate the contract and compare CSV headers. Test required and optional fields with extra columns enabled and disabled. |
| 75 min | Implement conversion and cell rules. Create a fixture with a typed duplicate, an invalid number, and a value below a bound. |
| 60–120 min | Verify rule output and CLI statuses, complete the exercises, and practice defending one design choice. |

Follow the [architecture and contract reference](README.md). Use the [exercises](EXERCISES.md), [explained solutions](SOLUTIONS.md), and [interview questions](INTERVIEW.md).

## MVP acceptance criteria

- [ ] The valid fixture returns `valid: true`, an empty issue list, and exit code 0.
- [ ] The invalid fixture returns 9 issues and exit code 1. ID `01` is a duplicate of integer ID `1`.
- [ ] A failed conversion emits a type issue and skips rules that require a parsed value.
- [ ] Header issues use `row: null` and cell issues have 1-based data record numbers.
- [ ] An invalid JSON contract or structurally malformed CSV returns exit code 2 and a diagnostic on stderr.

```bash
python3 -m ai_engineering validate examples/customers.csv examples/customers.schema.json
python3 -m ai_engineering validate examples/customers-invalid.csv examples/customers.schema.json
python3 -m unittest discover -s tests -v
```

## Portfolio and interview output

Show one JSON issue from the invalid fixture in your walkthrough and explain how a training pipeline could consume the exit status and error code.

**CV bullet:** Implemented a JSON-driven CSV validation engine with typed uniqueness, range and categorical checks, and structured error reports for pipeline integration.

**Interview talking point:** Contrast the integer uniqueness policy with the raw distinct counts from Day 1. Explain how schema checks catch rule configuration mistakes before the engine evaluates data.

## Stretch goals

- Add a composite uniqueness rule and use one fixture to cover duplicate tuples, optional components, and row numbers.
- Add cross-column date validation for a start date and an end date. Design how to collect issues when both values fail to parse.

## Reflection

- Which rule depends on a domain assumption you should confirm with a data owner?
- Which errors would you investigate before rerunning a training job?
- Which validated features can you hand off to Day 3, and what decisions remain about missing values?
