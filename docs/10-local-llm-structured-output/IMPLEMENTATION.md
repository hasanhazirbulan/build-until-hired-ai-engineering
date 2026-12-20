# Implementation — Read and modify the code

1. Inspect JobPosting fields and generate its JSON Schema.
2. Run the baseline against example 01, then remove its location line. Compare output.
3. Trace extract(): it bounds length, calls the selected backend, validates output, and checks whether every present value occurs in the source. On validation failure it retains a short diagnostic.
4. Replace the backend with a callable returning invalid JSON then valid JSON. Check that attempts is 2.
5. Run actual Ollama only if installed; compare output with expected.json and record failures.
6. Extend the fixture with an unlabeled paragraph and a conflicting location. Do not change the expected label to match the model.

MVP: bounded CLI, typed result, null handling, explicit unsupported response, local inference adapter, reproducible fixture and tests. No production document store or trained model.
