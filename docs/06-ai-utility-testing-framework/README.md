# Day 06 · AI Utility Testing Framework

Run reusable regression cases against Python utilities and produce a JSON summary suitable for automation.

```mermaid
flowchart LR
    Cases["Named cases"] --> Call["Execute callable"]
    Call --> Compare["Compare value or exception"]
    Compare --> Outcomes["Record pass or fail"]
    Outcomes --> Summary["JSON summary and exit code"]
```

## Try it

```bash
python3 -m ai_engineering.testing
python3 -m unittest discover -s tests -p test_utility_testing.py -v
```

| Demo case | Check | Expected |
| --- | --- | --- |
| Euclidean distance | Exact | 5 |
| Orthogonal cosine | Numeric tolerance | 0 |
| Zero-vector cosine | Exception type | ValueError |

The demo exits 0 when all cases pass and 1 when a case fails. Each JSON outcome includes the case name, pass flag, and diagnostic.

## Study path

- [Theory](THEORY.md)
- [Research](RESEARCH.md)
- [Architecture](ARCHITECTURE.md)
- [Implementation](IMPLEMENTATION.md)
- [Testing](TESTING.md)
- [Exercises](EXERCISES.md)
- [Worked solutions](SOLUTIONS.md)
- [Interview](INTERVIEW.md)
- [Common mistakes](COMMON_MISTAKES.md)
- [Daily assessment](DAILY_ASSESSMENT.md)
- [Workbook](WORKBOOK.md)
