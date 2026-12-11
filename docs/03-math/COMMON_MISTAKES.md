# Day 3 · Common mistakes

| Mistake | Consequence | Correction |
| --- | --- | --- |
| Use ordinary zip for unequal vectors | Trailing coordinates disappear silently | Pair with strict zip |
| Standardize the complete dataset before splitting | Held-out data influences preprocessing | Fit on training values and reuse the parameters |
| Divide by zero for a constant feature or zero vector | Scaling or cosine is undefined | Handle constant features and zero-vector cosine explicitly |

[Back to Day 3](README.md)
