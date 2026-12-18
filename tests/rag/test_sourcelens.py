from contextlib import closing
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ai_engineering.rag.api import create_app
from ai_engineering.rag.engine import HashEmbedding, SourceLens, connect, read_pages, split_text
from examples.rag.evaluate import evaluate


@pytest.fixture
def engine():
    with closing(connect()) as db:
        yield SourceLens(db)


@pytest.mark.parametrize("filename,data", [
    ("empty.txt", b""), ("wrong.csv", b"text"), ("invalid.txt", b"\xff"),
    ("oversize.txt", b"x" * 5_000_001),
])
def test_bad_uploads(filename, data):
    with pytest.raises(ValueError):
        read_pages(filename, data)


@pytest.mark.parametrize("size,overlap", [(0, 0), (3, 3), (3, -1)])
def test_invalid_chunk_settings(size, overlap):
    with pytest.raises(ValueError):
        list(split_text("a b c", size, overlap))


def test_chunks_overlap_without_redundant_tail():
    assert list(split_text("one two three four five", 3, 1)) == ["one two three", "three four five"]


def test_empty_text_is_rejected(engine):
    with pytest.raises(ValueError):
        engine.ingest("test.txt", b"  \n")


def test_duplicate_document_is_idempotent(engine):
    one = engine.ingest("test.txt", b"Eligible returns are permitted within 30 days.")
    two = engine.ingest("test.txt", b"Eligible returns are permitted within 30 days.")
    assert one == two
    assert engine.db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0] == 1


def test_names_are_display_only(engine):
    assert engine.ingest("../test.txt", b"A test document.")["filename"] == "test.txt"


def test_hash_vectors_are_deterministic():
    assert HashEmbedding().encode(["a phrase"]) == HashEmbedding().encode(["a phrase"])


@pytest.mark.parametrize("question,k,threshold", [
    ("", 1, 0), ("a" * 2001, 1, 0), ("text", 0, 0),
    ("text", 11, 0), ("text", 1, -1), ("text", 1, 1.1),
])
def test_invalid_retrieval_arguments(engine, question, k, threshold):
    with pytest.raises(ValueError):
        engine.retrieve(question, k, threshold)


def test_answers_use_exact_source_sentence(engine):
    engine.ingest("returns.txt", b"Eligible returns are permitted within 30 days. Keep your receipt.")
    result = engine.ask("How many days for eligible returns?")
    assert result["answer"] == "Eligible returns are permitted within 30 days."
    assert result["citations"][0]["filename"] == "returns.txt"


def test_empty_index_abstains(engine):
    assert engine.ask("Returns policy?")["status"] == "insufficient_evidence"


def test_unrelated_question_abstains(engine):
    engine.ingest("returns.txt", b"Eligible returns are permitted within 30 days.")
    assert engine.ask("How tall are volcanoes?")["citations"] == []


@pytest.mark.parametrize("selection", [
    [], [{"source": 9, "quote": "returns"}], [{"source": 1, "quote": "invented"}],
    [{"source": True, "quote": "returns"}], [{"source": 1, "quote": " "}], "invalid",
])
def test_bad_model_citations_abstain(engine, selection):
    engine.ingest("returns.txt", b"Eligible returns are permitted within 30 days.")
    engine.generator = lambda *_: selection
    assert engine.ask("Eligible returns?")["status"] == "insufficient_evidence"


def test_generated_quote_can_be_validated(engine):
    engine.ingest("returns.txt", b"Eligible returns are permitted within 30 days.")
    engine.generator = lambda *_: [{"source": 1, "quote": "within 30 days"}]
    assert engine.ask("Eligible returns?")["answer"] == "within 30 days"


def test_api_roundtrip(tmp_path):
    client = TestClient(create_app(tmp_path / "test.sqlite3"))
    assert client.get("/health").json() == {"status": "ok"}
    assert client.post("/documents", json={"filename": "returns.txt",
                        "text": "Eligible returns are allowed within 30 days."}).status_code == 201
    assert client.post("/ask", json={"question": "Eligible returns?"}).json()["status"] == "answered"


def test_api_rejects_invalid_request(tmp_path):
    client = TestClient(create_app(tmp_path / "test.sqlite3"))
    assert client.post("/ask", json={"question": "returns", "k": 0}).status_code == 422


def test_fixture_evaluation():
    result = evaluate()
    assert (result["hit_at_4"], result["citation_accuracy"], result["unsupported_abstention"]) == (1, 1, 1)


def test_streamlit_sample():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "apps/sourcelens/app.py").run(timeout=20)
    app.button[0].click().run(timeout=20)
    assert not app.exception and "30 days" in app.text[0].value


def test_exact_ranking_and_tie_order(engine):
    engine.ingest("z.txt", b"returns")
    engine.ingest("a.txt", b"returns")
    engine.ingest("other.txt", b"warranty coverage")
    assert [row["filename"] for row in engine.retrieve("returns")] == ["a.txt", "z.txt"]


def test_source_limit(engine):
    engine.ingest("one.txt", b"returns")
    engine.ingest("two.txt", b"returns")
    assert len(engine.retrieve("returns", k=1)) == 1
