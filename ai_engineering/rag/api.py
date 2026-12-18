"""Local HTTP API for document indexing and cited answers."""

from contextlib import closing
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .engine import MAX_BYTES, SourceLens, connect


class DocumentInput(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    text: str = Field(min_length=1, max_length=MAX_BYTES)


class QuestionInput(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    k: int = Field(default=4, ge=1, le=10)
    threshold: float = Field(default=0.25, ge=0, le=1)


class Citation(BaseModel):
    document_id: str
    filename: str
    chunk: int
    page: int | None
    quote: str
    score: float


class Answer(BaseModel):
    status: Literal["answered", "insufficient_evidence"]
    answer: str | None
    citations: list[Citation]


def create_app(path=None, *, embedder=None, generator=None):
    app = FastAPI(title="SourceLens")
    database_path = path if path is not None else os.getenv("SOURCELENS_DB", "sourcelens.sqlite3")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/documents", status_code=201)
    def ingest(data: DocumentInput):
        if not data.filename.lower().endswith((".txt", ".md")):
            raise HTTPException(422, "The JSON endpoint accepts TXT and Markdown.")
        try:
            with closing(connect(database_path)) as db:
                return SourceLens(db, embedder, generator).ingest(data.filename, data.text.encode())
        except ValueError as error:
            raise HTTPException(422, str(error)) from error

    @app.post("/ask", response_model=Answer)
    def ask(data: QuestionInput):
        try:
            with closing(connect(database_path)) as db:
                return SourceLens(db, embedder, generator).ask(data.question, data.k, data.threshold)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error

    return app


app = create_app()
