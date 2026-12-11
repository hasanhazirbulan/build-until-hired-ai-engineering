"""Run from the repository root with python3 -m examples.similarity_search_demo."""
from dataclasses import asdict
import json
from pathlib import Path

from src.similarity_search import Document, DocumentSearch
from src.similarity_search.evaluation import recall_at_k


def main():
    path = Path(__file__).resolve().parents[1] / "data" / "banking_documents.json"
    documents = [Document(**item) for item in json.loads(path.read_text(encoding="utf-8"))]
    query = "freeze lost debit card"
    matches = DocumentSearch(documents).search(query, k=2)
    print(json.dumps({
        "query": query,
        "matches": [asdict(match) for match in matches],
        "recall_at_2": recall_at_k([match.id for match in matches],
                                   {"card-freeze", "card-replace"}, 2),
    }, indent=2))


if __name__ == "__main__":
    main()
