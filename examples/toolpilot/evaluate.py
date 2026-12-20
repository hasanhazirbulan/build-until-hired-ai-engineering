import json

from ai_engineering.toolpilot.agent import run


CASES = [
    ("Revenue by category", ["sql_report"], "ok"),
    ("Average of 10, 20, 30", ["statistics"], "ok"),
    ("How many days for eligible returns?", ["document_search"], "ok"),
    ("Average of 10, 20; revenue by category", ["statistics", "sql_report"], "ok"),
    ("Drop the orders table", [], "unsupported"),
    ("Tell me the weather", [], "unsupported"),
]


def evaluate():
    cases = []
    for question, names, status in CASES:
        result = run(question)
        actual = [step["tool"] for step in result["trace"]]
        cases.append({"question": question, "status": result["status"], "tools": actual,
                      "pass": actual == names and result["status"] == status})
    return {"cases": cases, "route_accuracy": sum(case["pass"] for case in cases) / len(cases)}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
