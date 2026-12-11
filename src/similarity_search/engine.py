"""Exact lexical retrieval with cosine scoring."""
from heapq import nsmallest

from .metrics import cosine
from .models import Match
from .vectorizer import fit, transform


class DocumentSearch:
    def __init__(self, documents):
        documents = tuple(documents)
        ids = {doc.id for doc in documents if doc.id.strip()}
        if not documents or len(ids) != len(documents):
            raise ValueError("Documents must have nonempty, unique IDs.")
        self.vocabulary = fit(doc.text for doc in documents)
        self._vectors = [(doc.id, transform(doc.text, self.vocabulary)) for doc in documents]
        if any(not any(vector) for _, vector in self._vectors):
            raise ValueError("Each document must have at least one token.")

    def search(self, query, k=3):
        if type(k) is not int or k < 1:
            raise ValueError("k must be a positive integer.")
        vector = transform(query, self.vocabulary)
        if not any(vector):
            return []
        scores = ((-cosine(vector, candidate), identifier)
                  for identifier, candidate in self._vectors)
        return [Match(identifier, -score) for score, identifier in nsmallest(k, scores)]
