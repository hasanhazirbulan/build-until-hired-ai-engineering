import argparse
import json
from pathlib import Path

from ai_engineering.formless.engine import extract
from ai_engineering.local_model import OllamaJSON


def evaluate(backend=None):
    root = Path(__file__).parent
    cases = []
    for fixture in json.loads((root / "expected.json").read_text()):
        report = extract((root / fixture["file"]).read_text(), backend)
        actual = report.posting.model_dump() if report.posting else None
        expected = fixture["posting"]
        exact = actual == expected and (report.status == "ok" if expected else report.status == "invalid_output")
        cases.append({"file": fixture["file"], "status": report.status, "exact_match": exact,
                      "attempts": report.attempts})
    return {"cases": cases, "exact_match": sum(c["exact_match"] for c in cases) / len(cases)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model")
    args = parser.parse_args()
    print(json.dumps(evaluate(OllamaJSON(args.model) if args.model else None), indent=2))
