"""Deterministic bag-of-words vectors with a corpus-fitted vocabulary."""
from collections import Counter
import re


def tokenize(text):
    return re.findall(r"\b\w+\b", text.casefold())


def fit(texts):
    return tuple(sorted({token for text in texts for token in tokenize(text)}))


def transform(text, vocabulary):
    counts = Counter(tokenize(text))
    return tuple(counts[token] for token in vocabulary)
