import argparse
import json

from ai_engineering.local_model import OllamaJSON
from ai_engineering.toolpilot.agent import run


def main():
    parser = argparse.ArgumentParser(description="Run a bounded, read-only tool agent.")
    parser.add_argument("question")
    parser.add_argument("--model")
    args = parser.parse_args()
    try:
        result = run(args.question, OllamaJSON(args.model) if args.model else None)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
