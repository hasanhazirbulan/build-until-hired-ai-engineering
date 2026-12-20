import argparse
from pathlib import Path

from ai_engineering.formless.engine import extract
from ai_engineering.local_model import OllamaJSON


def main():
    parser = argparse.ArgumentParser(description="Extract a typed job posting from text.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--model", help="Use this local Ollama model instead of the offline baseline.")
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf-8") as stream:
            report = extract(stream.read(12_001), OllamaJSON(args.model) if args.model else None)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(report.model_dump_json(indent=2))
    return 0 if report.status == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
