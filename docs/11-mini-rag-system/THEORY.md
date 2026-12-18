# Theory and research

Retrieval augments the question with evidence selected at request time. Larger chunks add context but can raise the noise floor. Overlap retains context at boundaries and may produce near-duplicate matches. A production evaluation should distinguish retrieval misses from generation failures by recording gold sources and inspecting each stage separately.

1. Compare lexical token matching with MiniLM on the same paraphrased queries. [Sentence Transformers documentation](https://sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html)
2. Explain why exact quotes help readers verify provenance and why they cannot establish relevance by themselves.
3. Examine where the adapter requests JSON and how invalid citations affect the response. [Ollama generation documentation](https://docs.ollama.com/api/generate)
