# Day 1 · Common mistakes

| Mistake | Consequence | Correction |
| --- | --- | --- |
| Split a line on commas | Quoted fields become several cells | Use the CSV parser |
| Divide class counts by every row | Missing labels dilute each class fraction | Use the observed-label denominator and report missing labels separately |
| Use inferred numeric types as a data contract | A digit-only ID may lose leading zeros | Decide the intended type explicitly on Day 2 |

[Back to Day 1](README.md)
