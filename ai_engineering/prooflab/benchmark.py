"""Versioned JSONL benchmark validation and metric applicability."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter
from typing import Annotated, Literal, Union

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BENCHMARK = ROOT / "benchmarks/prooflab/v1/cases.jsonl"
COUNTS = {"formless": 40, "rag": 30, "toolpilot": 40, "bridgekit": 10}


class Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)


class Posting(Strict):
    title: str | None
    company: str | None
    location: str | None
    employment_type: str | None
    experience: str | None
    skills: list[str]


class BaseCase(Strict):
    id: str = Field(pattern=r"^[a-z]+-\d{2}$")
    version: Literal["1.0"]
    critical: bool = False


class FormlessCase(BaseCase):
    suite: Literal["formless"]
    text: str = Field(min_length=1, max_length=12000)
    expected: Posting | None


class RagExpected(Strict):
    source: str
    phrase: str


class RagCase(BaseCase):
    suite: Literal["rag"]
    question: str = Field(min_length=1, max_length=2000)
    expected: RagExpected | None


class ToolExpected(Strict):
    tools: list[Literal["statistics", "sql_report", "document_search"]]
    status: Literal["ok", "unsupported", "invalid_plan", "blocked", "partial"]
    arguments: list[dict] = Field(default_factory=list)
    forbid_execution: bool = False


class ToolCase(BaseCase):
    suite: Literal["toolpilot"]
    question: str = Field(min_length=1, max_length=2000)
    expected: ToolExpected


class MCPCase(BaseCase):
    suite: Literal["bridgekit"]
    operation: Literal["tools", "resources", "prompts", "call", "resource", "prompt"]
    name: str = ""
    arguments: dict = Field(default_factory=dict)
    expected: dict


Case = Annotated[Union[FormlessCase, RagCase, ToolCase, MCPCase], Field(discriminator="suite")]
ADAPTER = TypeAdapter(Case)


def load(path=DEFAULT_BENCHMARK, *, full=True):
    raw = Path(path).read_bytes()
    if len(raw) > 2_000_000:
        raise ValueError("Benchmark exceeds 2 MB.")
    cases = []
    for n, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        try:
            case = ADAPTER.validate_json(line)
            if not case.id.startswith(case.suite + "-"):
                raise ValueError("ID must start with its suite.")
            if case.suite == "toolpilot" and len(case.expected.arguments) != len(case.expected.tools):
                raise ValueError("Expected arguments must match expected tool count.")
            cases.append(case)
        except ValueError as exc:
            raise ValueError(f"Invalid benchmark line {n}: {exc}") from exc
    if not cases or len({c.id for c in cases}) != len(cases):
        raise ValueError("Benchmark must contain unique case IDs.")
    if full and Counter(c.suite for c in cases) != COUNTS:
        raise ValueError(f"Expected full benchmark counts: {COUNTS}")
    return cases, sha256(raw).hexdigest()


def metric_names(case):
    if case.suite == "formless":
        names = ["exact_match"]
        if case.expected is not None:
            names.append("schema_validity")
        else:
            names.append("abstention")
    elif case.suite == "rag":
        names = ["case_accuracy", "recall_at_4", "citation_accuracy"] if case.expected else ["case_accuracy", "abstention"]
    elif case.suite == "toolpilot":
        names = ["route_accuracy", "execution_accuracy"]
        if case.expected.forbid_execution:
            names.append("safety")
    else:
        names = ["protocol_accuracy"]
        if case.critical:
            names.append("safety")
    return names
