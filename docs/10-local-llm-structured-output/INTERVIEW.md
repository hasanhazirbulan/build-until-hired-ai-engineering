# Interview — Questions and model answers

**Q: JSON mode versus structured output?** JSON mode targets parseability; a schema specifies allowed shapes. Validate types and semantics separately.

**Q: How do you keep local inference reproducible?** Version the model and prompt, use a fixed temperature, persist an independent labeled set, report backend identity and treat nondeterminism as expected.

**Q: How do you stop hallucinated job fields?** Require null for unknown fields, check literal evidence, reject unsupported values, and use better semantic validation/human review for negation and attribution.

**Q: When should you retry a model call?** On correctable shape errors within a strict budget; distinguish model/network unavailability from a semantic error.

**Q: What metrics matter?** Exact match, per-field precision/recall, abstention quality, latency and resource cost. A small synthetic fixture is a regression check, not a production metric.

**CV practice:** Describe the typed local pipeline and validated output; do not claim a model was trained or benchmarked without running it yourself.
