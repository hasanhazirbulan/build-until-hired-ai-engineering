"""Document ingestion, exact retrieval, and evidence validation."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import PurePath
import re
import sqlite3

from ai_engineering.maths import cosine

MAX_BYTES = 5_000_000
MAX_CHUNKS = 300
STOPWORDS = set("a an are can do does for how i in is it many of on or the to what when where who with you your".split())


def terms(text):
    return [word for word in re.findall(r"\w+", text.casefold()) if word not in STOPWORDS]


class HashEmbedding:
    """Deterministic token-based baseline for offline execution."""

    key = "hash-512-v1"

    def encode(self, texts):
        vectors = []
        for text in texts:
            vector = [0.0] * 512
            for word, count in Counter(terms(text)).items():
                index = int.from_bytes(sha256(word.encode()).digest()[:4], "big") % len(vector)
                vector[index] += count
            vectors.append(vector)
        return vectors


class MiniLMEmbedding:
    key = "sentence-transformers/all-MiniLM-L6-v2"

    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(self.key, device="cpu")

    def encode(self, texts):
        return self.model.encode(texts, normalize_embeddings=True).tolist()


def read_pages(filename, content):
    if not 0 < len(content) <= MAX_BYTES:
        raise ValueError("Upload a nonempty file up to 5 MB.")
    extension = PurePath(filename).suffix.lower()
    if extension in {".txt", ".md"}:
        return [(None, content.decode("utf-8-sig"))]
    if extension == ".pdf":
        import pymupdf
        try:
            with pymupdf.open(stream=content, filetype="pdf") as document:
                if document.needs_pass or len(document) > 100:
                    raise ValueError("Use an unlocked PDF of at most 100 pages.")
                return [(page.number + 1, page.get_text()) for page in document]
        except pymupdf.FileDataError as error:
            raise ValueError("Invalid PDF document.") from error
    raise ValueError("Use TXT, Markdown, or a text-based PDF.")


def split_text(text, size=90, overlap=20):
    if not 0 <= overlap < size:
        raise ValueError("Overlap must be smaller than a positive chunk size.")
    words = text.split()
    for start in range(0, len(words), size - overlap):
        end = start + size
        yield " ".join(words[start:end])
        if end >= len(words):
            break


def connect(path=":memory:"):
    db = sqlite3.connect(path, check_same_thread=False)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY, filename TEXT NOT NULL, embedding TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS chunks (
            document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            ordinal INTEGER NOT NULL, page INTEGER, text TEXT NOT NULL, vector TEXT NOT NULL,
            PRIMARY KEY (document_id, ordinal)
        );
    """)
    return db


class SourceLens:
    def __init__(self, db, embedder=None, generator=None):
        self.db = db
        self.embedder = embedder if embedder is not None else HashEmbedding()
        self.generator = generator

    def ingest(self, filename, content):
        filename = PurePath(filename.replace("\\", "/")).name
        document_id = sha256(f"{self.embedder.key}\0{filename}\0".encode() + content).hexdigest()
        indexed = self.db.execute("SELECT COUNT(*) FROM chunks WHERE document_id = ?", (document_id,)).fetchone()[0]
        if indexed:
            return {"id": document_id, "filename": filename, "chunks": indexed}
        chunks = []
        for page, text in read_pages(filename, content):
            for chunk in split_text(text):
                chunks.append((page, chunk))
                if len(chunks) > MAX_CHUNKS:
                    raise ValueError("Document exceeds 300 chunks.")
        if not chunks:
            raise ValueError("The document contains no readable text.")
        vectors = self.embedder.encode([text for _, text in chunks])
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO documents VALUES (?, ?, ?)",
                            (document_id, filename, self.embedder.key))
            self.db.executemany("INSERT OR IGNORE INTO chunks VALUES (?, ?, ?, ?, ?)",
                                [(document_id, number, page, text, json.dumps(vector, allow_nan=False))
                                 for number, ((page, text), vector) in
                                 enumerate(zip(chunks, vectors, strict=True), 1)])
        return {"id": document_id, "filename": filename, "chunks": len(chunks)}

    def retrieve(self, question, k=4, threshold=0.25):
        if not question.strip() or len(question) > 2000:
            raise ValueError("Question must contain 1–2,000 characters.")
        if type(k) is not int or not 1 <= k <= 10 or not 0 <= threshold <= 1:
            raise ValueError("Use k from 1 to 10 and a threshold from 0 to 1.")
        query, = self.embedder.encode([question])
        if not any(query):
            return []
        results = []
        for key, filename, ordinal, page, snippet, encoded in self.db.execute("""
            SELECT d.id, d.filename, c.ordinal, c.page, c.text, c.vector
            FROM documents d JOIN chunks c ON c.document_id = d.id
            WHERE d.embedding = ?
        """, (self.embedder.key,)):
            vector = json.loads(encoded)
            if not any(vector):
                continue
            if isinstance(self.embedder, HashEmbedding) and not set(terms(question)).intersection(terms(snippet)):
                continue
            score = cosine(query, vector)
            if score >= threshold:
                results.append(dict(document_id=key, filename=filename, chunk=ordinal,
                                    page=page, quote=snippet, score=score))
        return sorted(results, key=lambda row: (-row["score"], row["filename"],
                                               row["document_id"], row["chunk"]))[:k]

    def ask(self, question, k=4, threshold=0.25):
        evidence = self.retrieve(question, k, threshold)
        abstention = {"status": "insufficient_evidence", "answer": None, "citations": []}
        if not evidence:
            return abstention
        if self.generator is None:
            chosen = [dict(evidence[0])]
            sentences = re.split(r"(?<=[.!?])\s+", chosen[0]["quote"])
            query_terms = set(terms(question))
            chosen[0]["quote"] = max(sentences, key=lambda sentence: len(query_terms.intersection(terms(sentence))))
        else:
            selection = self.generator(question, evidence)
            if not isinstance(selection, list) or not selection:
                return abstention
            chosen = []
            for item in selection:
                if not isinstance(item, dict):
                    return abstention
                index, quote = item.get("source"), item.get("quote")
                if (type(index) is not int or not 1 <= index <= len(evidence)
                        or not isinstance(quote, str) or not quote.strip()
                        or quote not in evidence[index - 1]["quote"]):
                    return abstention
                chosen.append({**evidence[index - 1], "quote": quote})
        return {"status": "answered", "answer": "\n\n".join(row["quote"] for row in chosen),
                "citations": chosen}
