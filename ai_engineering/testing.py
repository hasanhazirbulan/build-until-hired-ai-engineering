"""Small reusable regression suites for deterministic Python utilities."""

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from typing import Callable

from .maths import cosine, euclidean


def exact(actual, expected):
    return actual == expected


def close(actual, expected):
    return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12)


@dataclass(frozen=True)
class Case:
    name: str
    call: Callable
    expected: object = None
    compare: Callable = exact
    raises: type[Exception] | None = None


@dataclass(frozen=True)
class Outcome:
    name: str
    passed: bool
    detail: str


def run_cases(cases):
    """Evaluate all cases and report failures without aborting the suite."""
    outcomes = []
    for case in cases:
        try:
            actual = case.call()
        except Exception as error:
            passed = case.raises is not None and isinstance(error, case.raises)
            detail = f"{type(error).__name__}: {error}"
        else:
            if case.raises is not None:
                passed = False
                detail = f"Expected {case.raises.__name__}, returned {actual!r}"
            else:
                try:
                    passed = bool(case.compare(actual, case.expected))
                    detail = "Matched" if passed else f"Expected {case.expected!r}, got {actual!r}"
                except Exception as error:
                    passed = False
                    detail = f"Comparator failed: {type(error).__name__}: {error}"
        outcomes.append(Outcome(case.name, passed, detail))
    return outcomes


def demo_cases():
    return [
        Case("Euclidean distance", lambda: euclidean([0, 0], [3, 4]), 5),
        Case("Cosine of orthogonal vectors", lambda: cosine([1, 0], [0, 1]), 0, close),
        Case("Undefined zero-vector cosine", lambda: cosine([0, 0], [1, 0]), raises=ValueError),
    ]


def main(argv=None):
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    outcomes = run_cases(demo_cases())
    print(json.dumps({"passed": sum(outcome.passed for outcome in outcomes),
                      "total": len(outcomes),
                      "cases": [asdict(outcome) for outcome in outcomes]}, indent=2))
    return int(not all(outcome.passed for outcome in outcomes))


if __name__ == "__main__":
    sys.exit(main())
