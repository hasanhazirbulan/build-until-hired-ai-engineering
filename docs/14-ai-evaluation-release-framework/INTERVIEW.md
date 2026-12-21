# Interview — model answers

**Q: How do unit tests and evaluations differ?** A unit test checks a defined behavior; an evaluation aggregates independent labeled examples to measure quality. Both are needed.

**Q: How do you evaluate a RAG system?** Separate retrieval recall, correct grounded citations, answerability/abstention and latency. Evaluate answer relevance and negatives rather than merely checking a source exists.

**Q: What is a release gate?** A policy applied to measured outcomes; it blocks threshold failures, critical failures, unavailable metrics and unacceptable comparable regressions.

**Q: How do you handle timeouts?** Set bounded per-case deadlines, terminate a stuck worker and count failures in applicable denominators. Preserve error categories.

**Q: How do you compare experiments?** Match benchmark digest, backend and denominators; persist run identity, policy and metrics. Pin model versions and repeat runs for actual model variability.

**Q: Can 91.7% synthetic accuracy be claimed as production accuracy?** No. It measures this curated local fixture only.

**CV practice:** After personally reviewing and reproducing the work, describe the modular evaluation framework, 120 versioned benchmark cases and fail-closed release gate. Avoid claiming a production deployment or measured Ollama performance.
