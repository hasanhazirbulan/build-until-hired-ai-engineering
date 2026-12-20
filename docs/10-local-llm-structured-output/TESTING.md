# Testing — Formless

Run `python -m unittest discover -s tests/formless -v` and `python -m examples.formless.evaluate`.

18 local unit/contract tests passed on Python 3.12. They cover valid records, missing fields, type errors, extra keys, duplicate skills, exact grounding, input limits, retry limits, model unavailability, JSON Schema in the Ollama HTTP payload and the fixture. The HTTP request is mocked for contract testing. No live Ollama service was available.

The fixture has three expected postings and one unsupported text. Exact record match is 4/4 for the rule baseline. Compare actual versus expected, do not compute only the successful cases. A live model must be measured separately using --model. Add held-out examples including multilingual text, conflicting facts, long inputs, and embedded instructions.
