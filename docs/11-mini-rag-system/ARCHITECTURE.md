# Architecture

1. The [engine](../../ai_engineering/rag/engine.py) decodes UTF-8 text or extracts pages from a PDF, then creates overlapping chunks.
2. Embedding is a replaceable callable interface. The SQLite document identity includes the embedding key and content hash, and queries only compare vectors from the selected embedding space.
3. Retrieval ranks eligible chunks by cosine, using source and chunk identifiers to resolve ties.
4. The [Ollama adapter](../../ai_engineering/rag/ollama.py) asks a local model to select verbatim passages. SourceLens discards responses containing invalid source IDs or changed quotes.
5. The [Streamlit app](../../apps/sourcelens/app.py) presents exact quotes. The [FastAPI app](../../ai_engineering/rag/api.py) provides validated JSON request and answer schemas.

Exact search scans the stored vectors on each request. This design is suited to a small local corpus. The JSON API's input validation does not enforce an ingress body limit before parsing.
