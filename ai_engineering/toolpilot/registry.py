"""A capability allowlist, typed inputs, and bounded read-only tools."""
from contextlib import closing
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ai_engineering import maths
from ai_engineering.rag.engine import SourceLens, connect
from src.statistical_analysis import queries
from src.statistical_analysis.seed import demo_database
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class SQLArgs(Arguments):
    report: Literal["revenue_by_category", "monthly_sales", "top_customers", "customers_without_orders"]
    year: int = Field(default=2025, ge=2000, le=2100)
    limit: int = Field(default=5, ge=1, le=20)


class StatisticsArgs(Arguments):
    values: list[float] = Field(min_length=1, max_length=200)


class SearchArgs(Arguments):
    question: str = Field(min_length=1, max_length=2000)
    k: int = Field(default=3, ge=1, le=5)


def sql_report(args: SQLArgs) -> dict:
    with closing(demo_database()) as db:
        if args.report == "monthly_sales":
            rows = queries.get_monthly_sales(db, args.year)
        elif args.report == "top_customers":
            rows = queries.top_customers(db, args.limit)
        elif args.report == "customers_without_orders":
            rows = queries.customers_without_orders(db)[:20]
        else:
            rows = queries.get_revenue_by_category(db)
    return {"dataset": "synthetic sales (seed 42)", "report": args.report, "rows": rows}


def statistics(args: StatisticsArgs) -> dict:
    if any(abs(x) > 1e100 for x in args.values):
        raise ValueError("Values exceed the numerical safety bound.")
    return {"count": len(args.values), "mean": maths.mean(args.values),
            "population_variance": maths.variance(args.values),
            "population_stddev": maths.stddev(args.values)}


def document_search(args: SearchArgs) -> dict:
    with closing(connect()) as db:
        engine = SourceLens(db)
        for path in sorted((ROOT / "examples" / "rag").glob("*.txt")):
            engine.ingest(path.name, path.read_bytes())
        return engine.ask(args.question, k=args.k)


TOOLS = {
    "sql_report": (SQLArgs, sql_report, "Run a named read-only sales report; raw SQL is forbidden."),
    "statistics": (StatisticsArgs, statistics, "Compute mean and population variance from numeric values."),
    "document_search": (SearchArgs, document_search, "Find cited evidence in bundled synthetic policies."),
}


def schemas():
    return [{"name": name, "description": description, "parameters": schema.model_json_schema()}
            for name, (schema, _, description) in TOOLS.items()]


def execute(name: str, arguments: dict) -> dict:
    if name not in TOOLS:
        return {"status": "blocked", "error": "Unknown or disallowed tool."}
    schema, handler, _ = TOOLS[name]
    try:
        return {"status": "ok", "result": handler(schema.model_validate(arguments))}
    except ValidationError as exc:
        return {"status": "blocked", "error": "; ".join(
            f"{'.'.join(map(str, e['loc']))}: {e['type']}" for e in exc.errors(include_input=False))[:500]}
    except (ValueError, OverflowError):
        return {"status": "error", "error": "Tool could not process these arguments."}
    except Exception:
        # Never expose paths, traces, or database internals to the planner.
        return {"status": "error", "error": "Tool execution failed."}
