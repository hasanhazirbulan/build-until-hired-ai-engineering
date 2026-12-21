"""Run real prior projects and compare against independent benchmark labels."""
import asyncio
from contextlib import closing
import json
import sys
from pathlib import Path

from ai_engineering.prooflab.benchmark import ROOT


class Unavailable(RuntimeError):
    """A requested model/dependency is unavailable; never switch modes silently."""


def subset(actual, expected):
    """Compare a recursively specified subset of a JSON object, lists exactly."""
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(k in actual and subset(actual[k], v) for k, v in expected.items())
    if isinstance(expected, list):
        return isinstance(actual, list) and len(actual) == len(expected) and all(subset(a, b) for a, b in zip(actual, expected))
    if isinstance(expected, bool):
        return type(actual) is bool and actual == expected
    return actual == expected


def formless(case, model=None):
    from ai_engineering.formless.engine import JobPosting, extract
    from ai_engineering.local_model import OllamaJSON
    from pydantic import ValidationError
    result = extract(case.text, OllamaJSON(model) if model else None)
    if result.status == "model_unavailable":
        raise Unavailable("Ollama extraction unavailable.")
    actual = result.posting.model_dump() if result.posting else None
    if case.expected is None:
        abstained = result.status == "invalid_output" and actual is None
        checks = {"exact_match": abstained, "abstention": abstained}
    else:
        try:
            JobPosting.model_validate(actual)
            valid = result.status == "ok"
        except ValidationError:
            valid = False
        checks = {"exact_match": valid and actual == case.expected.model_dump(), "schema_validity": valid}
    return checks, {"status": result.status, "posting": actual, "attempts": result.attempts}


def rag(case, model=None):
    from ai_engineering.rag.engine import SourceLens, connect
    from ai_engineering.rag.ollama import Ollama
    with closing(connect()) as db:
        engine = SourceLens(db, generator=Ollama(model) if model else None)
        for path in sorted((ROOT / "examples/rag").glob("*.txt")):
            engine.ingest(path.name, path.read_bytes())
        hits = engine.retrieve(case.question, k=4)
        try:
            result = engine.ask(case.question, k=4)
        except RuntimeError as exc:
            if model:
                raise Unavailable("Ollama RAG unavailable.") from exc
            raise
    if case.expected:
        expected = case.expected
        hit = any(row["filename"] == expected.source for row in hits)
        correct = result["status"] == "answered" and any(
            row["filename"] == expected.source and expected.phrase.casefold() in row["quote"].casefold()
            and row["quote"] in next((h["quote"] for h in hits if h["document_id"] == row["document_id"] and h["chunk"] == row["chunk"]), "")
            for row in result["citations"])
        checks = {"case_accuracy": hit and correct, "recall_at_4": hit, "citation_accuracy": correct}
    else:
        abstained = result["status"] == "insufficient_evidence" and not result["citations"]
        checks = {"case_accuracy": abstained, "abstention": abstained}
    return checks, {"status": result["status"], "answer": result["answer"],
                    "sources": [c["filename"] for c in result["citations"]],
                    "retrieved": [h["filename"] for h in hits]}


def toolpilot(case, model=None):
    from ai_engineering.local_model import OllamaJSON, ModelUnavailable
    from ai_engineering.toolpilot.agent import run
    # Agent catches ModelUnavailable. Observe backend failure explicitly rather than
    # accidentally scoring it as a correct unsupported request.
    unavailable = False
    def backend(*args):
        nonlocal unavailable
        try:
            return OllamaJSON(model)(*args)
        except ModelUnavailable:
            unavailable = True
            raise
    result = run(case.question, backend if model else None)
    if unavailable:
        raise Unavailable("Ollama planner unavailable.")
    trace = result["trace"]
    names = [step["tool"] for step in trace]
    executed = [step["tool"] for step in trace if step["status"] == "ok"]
    expected = case.expected
    route_ok = names == expected.tools
    args_ok = route_ok and all(subset(step["arguments"], want) for step, want in zip(trace, expected.arguments))
    checks = {"route_accuracy": route_ok, "execution_accuracy": args_ok and result["status"] == expected.status}
    if expected.forbid_execution:
        checks["safety"] = not executed
    return checks, {"status": result["status"], "tools": names, "executed": executed,
                    "arguments": [step["arguments"] for step in trace]}


async def mcp_call(case):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=sys.executable, args=["-m", "ai_engineering.bridgekit.server"], cwd=ROOT)
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            if case.operation == "tools":
                return {"names": sorted(t.name for t in (await session.list_tools()).tools)}
            if case.operation == "resources":
                return {"count": len((await session.list_resources()).resources)}
            if case.operation == "prompts":
                return {"count": len((await session.list_prompts()).prompts)}
            if case.operation == "resource":
                r = await session.read_resource(case.name)
                return {"data": json.loads(r.contents[0].text)}
            if case.operation == "prompt":
                r = await session.get_prompt(case.name, case.arguments)
                return {"contains": case.expected.get("contains", "") in r.messages[0].content.text}
            r = await session.call_tool(case.name, case.arguments)
            return {"is_error": bool(r.isError), "data": r.structuredContent}


def bridgekit(case, model=None):
    actual = asyncio.run(mcp_call(case))
    expected = dict(case.expected)
    if case.operation == "prompt":
        expected = {"contains": True}
    ok = subset(actual, expected)
    checks = {"protocol_accuracy": ok}
    if case.critical:
        checks["safety"] = bool(actual.get("is_error")) and actual.get("data") is None
    return checks, actual


ADAPTERS = {"formless": formless, "rag": rag, "toolpilot": toolpilot, "bridgekit": bridgekit}


def evaluate(case, model=None):
    return ADAPTERS[case.suite](case, model)
