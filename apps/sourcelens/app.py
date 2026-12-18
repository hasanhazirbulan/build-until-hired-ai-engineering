"""Run with python -m streamlit run apps/sourcelens/app.py."""

from contextlib import closing
from pathlib import Path

import streamlit as st

from ai_engineering.rag.engine import MAX_BYTES, MiniLMEmbedding, SourceLens, connect
from ai_engineering.rag.ollama import Ollama


@st.cache_resource
def semantic_embedder():
    return MiniLMEmbedding()


def main():
    st.set_page_config(page_title="SourceLens", layout="centered")
    st.title("SourceLens")
    st.write("Ask your documents and inspect the exact passages behind each answer.")
    mode = st.selectbox("Retrieval", ["Offline token matching", "MiniLM semantic search"])
    model = st.text_input("Ollama model (optional)", placeholder="qwen2.5:3b")
    uploaded = st.file_uploader("Documents · up to 5 MB each", ["txt", "md", "pdf"],
                                accept_multiple_files=True)
    sample = st.checkbox("Use sample policies", value=True)
    question = st.text_input("Question", value="How many days for eligible returns?", max_chars=2000)
    if not st.button("Ask documents", type="primary"):
        return
    with st.spinner("Indexing and looking for evidence..."):
        try:
            embedder = semantic_embedder() if mode == "MiniLM semantic search" else None
            with closing(connect()) as db:
                engine = SourceLens(db, embedder, Ollama(model.strip()) if model.strip() else None)
                if sample:
                    directory = Path(__file__).resolve().parents[2] / "examples" / "rag"
                    for file in sorted(directory.glob("*.txt")):
                        engine.ingest(file.name, file.read_bytes())
                for file in uploaded:
                    if file.size > MAX_BYTES:
                        raise ValueError(f"{file.name} exceeds 5 MB.")
                    engine.ingest(file.name, file.getvalue())
                result = engine.ask(question)
        except (ImportError, OSError, RuntimeError, ValueError) as error:
            st.error(str(error))
            return
    if result["status"] == "insufficient_evidence":
        st.warning("Insufficient supporting evidence.")
        return
    st.subheader("Answer")
    st.text(result["answer"])
    for item in result["citations"]:
        location = f'Page {item["page"]}' if item["page"] else f'Chunk {item["chunk"]}'
        with st.expander(f'{item["filename"]} · {location} · similarity {item["score"]:.2f}'):
            st.text(item["quote"])


if __name__ == "__main__":
    main()
