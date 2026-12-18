"""Measure retrieval hit rate, citation accuracy, and abstention on sample cases."""

from contextlib import closing
import json
from pathlib import Path

from ai_engineering.rag.engine import SourceLens, connect


def evaluate():
    cases = [
        ("How many days for eligible returns?", "returns.txt", "30 days"),
        ("Is accidental damage excluded?", "warranty.txt", "excludes accidental damage"),
        ("When do domestic deliveries arrive?", "shipping.txt", "three business days"),
        ("What is the temperature on Mars?", None, None),
        ("Which dinosaurs lived in forests?", None, None),
    ]
    with closing(connect()) as db:
        engine = SourceLens(db)
        for file in sorted(Path(__file__).with_name("returns.txt").parent.glob("*.txt")):
            engine.ingest(file.name, file.read_bytes())
        results = []
        for question, source, phrase in cases:
            result = engine.ask(question)
            retrieved = engine.retrieve(question)
            results.append(dict(question=question, expected_source=source,
                                hit_at_4=any(row["filename"] == source for row in retrieved) if source else None,
                                citation_correct=any(row["filename"] == source and phrase in row["quote"]
                                                     for row in result["citations"]) if source else None,
                                abstained=result["status"] == "insufficient_evidence"))
    answerable = [row for row in results if row["expected_source"]]
    unsupported = [row for row in results if not row["expected_source"]]
    return dict(hit_at_4=sum(row["hit_at_4"] for row in answerable) / len(answerable),
                citation_accuracy=sum(row["citation_correct"] for row in answerable) / len(answerable),
                unsupported_abstention=sum(row["abstained"] for row in unsupported) / len(unsupported),
                cases=results)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
