"""CLI for dataset profiling, validation and numerical demonstrations."""
import argparse
import csv
import json
import sys

from . import maths
from .inspector import inspect_csv
from .validation import validate_csv


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build Until Hired AI Engineering")
    commands = parser.add_subparsers(dest="command", required=True)
    inspector = commands.add_parser("inspect")
    inspector.add_argument("csv")
    inspector.add_argument("--target")
    validator = commands.add_parser("validate")
    validator.add_argument("csv")
    validator.add_argument("schema")
    math = commands.add_parser("math")
    math.add_argument("values", nargs="+", type=float)
    args = parser.parse_args(argv)
    status = 0
    try:
        if args.command == "inspect":
            report = inspect_csv(args.csv, args.target)
        elif args.command == "validate":
            with open(args.schema, encoding="utf-8") as stream:
                schema = json.load(stream, parse_constant=reject_constant)
            report = validate_csv(args.csv, schema)
            status = 0 if report["valid"] else 1
        else:
            report = {name: getattr(maths, name)(args.values)
                      for name in ("mean", "variance", "stddev", "zscore", "minmax")}
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, csv.Error, ArithmeticError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return status


if __name__ == "__main__":
    sys.exit(main())
