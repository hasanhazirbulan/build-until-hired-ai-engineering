# Day 2 · Common mistakes

| Mistake | Consequence | Correction |
| --- | --- | --- |
| Infer allowed values from a tiny sample | Legitimate future records may fail | Check the domain requirements |
| Run bounds after failed conversion | One bad cell emits confusing secondary errors | Skip typed checks after conversion failure |
| Compare numeric identifiers as raw text | `01` and `1` may pass integer uniqueness | Compare typed values |

[Back to Day 2](README.md)
