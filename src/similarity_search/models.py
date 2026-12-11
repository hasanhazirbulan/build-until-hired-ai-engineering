"""Inputs and results for the banking-document demo."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    id: str
    text: str


@dataclass(frozen=True)
class Match:
    id: str
    score: float
