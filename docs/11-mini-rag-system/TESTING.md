# Testing and limitations

Run `python -m pytest tests/rag -q` after installing the base requirements. Tests cover input checks, overlap, idempotent indexing, ordering inputs, missing evidence, malformed model selections, API requests, fixture evaluation, and the Streamlit demo interaction.

The offline evaluation checks whether the expected source appears among four candidates, whether an answer includes the expected source phrase, and whether unsupported questions abstain. Its five cases are a smoke test. Use harder negatives and a labeled held-out corpus before tuning thresholds for real documents.

The Ollama path is tested using injected model selections. Running real model inference requires a local Ollama model. Semantic retrieval and PDF support require the optional dependencies. The API assumes trusted local access.
