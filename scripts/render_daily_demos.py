"""Render looping visual replays from executed Day 10, 12 and 13 results.

Requires Pillow; does not require an LLM. Run from the repository root:
python -m scripts.render_daily_demos
"""
import asyncio
import json
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont

from ai_engineering.formless.engine import extract
from ai_engineering.toolpilot.agent import run
from examples.formless.evaluate import evaluate as extraction_evaluation
from examples.toolpilot.evaluate import evaluate as agent_evaluation
from examples.bridgekit.client import demo as mcp_demo

ROOT = Path(__file__).resolve().parents[1]
SIZE = (920, 520)
BG, PANEL, LINE, TEXT, MUTED, ACCENT = "#101725", "#182335", "#32435c", "#edf3fc", "#a4b5cd", "#54e5c1"


def font(size, *, bold=False, mono=False):
    name = "DejaVuSansMono.ttf" if mono else "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default(size=size)


def draw_frame(project, day, caption, command, lines, step, total, status):
    im = Image.new("RGB", SIZE, BG)
    d = ImageDraw.Draw(im)
    d.text((36, 25), f"BUILD UNTIL HIRED  /  DAY {day}", font=font(15, bold=True), fill=ACCENT)
    d.text((36, 52), project, font=font(33, bold=True), fill=TEXT)
    d.text((36, 94), caption, font=font(18), fill=MUTED)
    d.rounded_rectangle((36, 135, 884, 453), radius=15, fill=PANEL, outline=LINE, width=2)
    d.rounded_rectangle((52, 151, 868, 207), radius=9, fill=BG)
    d.text((68, 163), command, font=font(15, mono=True), fill=TEXT)
    y = 226
    for i, line in enumerate(lines):
        for piece in textwrap.wrap(line, width=76, break_long_words=True) or [""]:
            if y > 425:
                raise ValueError("Demo frame overflow: " + project)
            d.text((65, y), piece, font=font(18, mono=True), fill=ACCENT if i == 0 else TEXT)
            y += 26
    d.text((36, 474), f"ACTUAL OUTPUT REPLAY  •  {status}", font=font(15, bold=True), fill=ACCENT)
    for n in range(total):
        x = 720 + n * 37
        d.rounded_rectangle((x, 478, x + 25, 485), radius=3, fill=ACCENT if n == step else LINE)
    return im


def save(folder, project, day, steps, evaluation):
    target = ROOT / "docs" / folder
    (target / "evaluation.json").write_text(json.dumps(evaluation, indent=2, ensure_ascii=False) + "\n")
    frames = [draw_frame(project, day, *step[:3], i, len(steps), step[3])
              for i, step in enumerate(steps)]
    frames[0].save(target / "demo.gif", save_all=True, append_images=frames[1:],
                   duration=[3100] * (len(frames)-1) + [3800], loop=0, optimize=True)


def main():
    fixture = ROOT / "examples" / "formless"
    reports = [extract((fixture / filename).read_text()).model_dump()
               for filename in ("01.txt", "02.txt", "04.txt")]
    a, b, c = reports
    p = a["posting"]
    save("10-local-llm-structured-output", "Formless AI", "10", [
        ("Job vacancy → typed JSON", "$ python -m ai_engineering.formless examples/formless/01.txt",
         [f"status: {a['status']}    backend: {a['backend']}", f"title: {p['title']}",
          f"company: {p['company']}    location: {p['location']}",
          f"experience: {p['experience']}    type: {p['employment_type']}",
          f"skills: {', '.join(p['skills'])}", f"attempts: {a['attempts']}"], "VALIDATED"),
        ("Missing data remains unknown", "$ python -m ai_engineering.formless examples/formless/02.txt",
         [f"status: {b['status']}", f"title: {b['posting']['title']}",
          f"location: {json.dumps(b['posting']['location'])}", f"experience: {json.dumps(b['posting']['experience'])}",
          f"skills: {', '.join(b['posting']['skills'])}"], "NO GUESSES"),
        ("Unsupported text does not become a vacancy", "$ python -m ai_engineering.formless examples/formless/04.txt",
         [f"status: {c['status']}", f"posting: {json.dumps(c['posting'])}", f"attempts: {c['attempts']}", c["errors"][-1]], "REJECTED"),
    ], extraction_evaluation())

    stats = run("Average of 10, 20, 30")["trace"][0]
    sql = run("Revenue by category")["trace"][0]
    rag = run("How many days for eligible returns?")["trace"][0]
    blocked = run("Drop the orders table")
    save("12-tool-calling-ai-agent", "ToolPilot", "12", [
        ("Route a numeric question to a math capability", '$ python -m ai_engineering.toolpilot "Average of 10, 20, 30"',
         [f"tool: {stats['tool']}   status: {stats['status']}", f"arguments: {stats['arguments']}",
          f"mean: {stats['result']['mean']}", f"population variance: {stats['result']['population_variance']:.4f}"], "EXECUTED"),
        ("Route analytics to a named read-only report", '$ python -m ai_engineering.toolpilot "Revenue by category"',
         [f"tool: {sql['tool']}    report: {sql['result']['report']}",
          *[f"{r['category']:<15} {r['revenue_cents']:>10,} cents" for r in sql["result"]["rows"]]], "EXECUTED"),
        ("Retrieve evidence instead of inventing an answer", '$ python -m ai_engineering.toolpilot "How many days for eligible returns?"',
         [f"tool: {rag['tool']}", f"status: {rag['result']['status']}", rag["result"]["answer"],
          f"source: {rag['result']['citations'][0]['filename']}"], "CITED"),
        ("Unsupported destructive request is not executed", '$ python -m ai_engineering.toolpilot "Drop the orders table"',
         [f"status: {blocked['status']}", f"trace: {blocked['trace']}", "No tool call executed."], "BLOCKED"),
    ], agent_evaluation())

    result = asyncio.run(mcp_demo())
    save("13-mcp-server", "BridgeKit", "13", [
        ("Actual MCP subprocess client discovers capabilities", "$ python -m examples.bridgekit.client",
         [f"{len(result['tools'])} tools / {len(result['resources'])} resources / {len(result['prompts'])} prompts",
          *result["tools"]], "DISCOVERED"),
        ("Invoke a previous project via the protocol", "tools/call dataset_profile {dataset: customers}",
         [f"row_count: {result['profile']['row_count']}", f"column_count: {result['profile']['column_count']}",
          f"missing income: {result['profile']['columns']['income']['missing']}",
          f"dataset IDs: {', '.join(result['catalog']['datasets'])}"], "STRUCTURED RESULT"),
        ("Get a sourced policy result", "tools/call document_search",
         [f"status: {result['answer']['status']}", result["answer"]["answer"],
          f"source: {result['answer']['citations'][0]['filename']}"], "CITED"),
        ("A caller cannot choose arbitrary local files", "tools/call dataset_profile {dataset: ../secret}",
         [f"protocol isError: {str(result['unsafe_dataset_blocked']).lower()}",
          "Dataset must match an allowlisted identifier.",
          f"prompts: {', '.join(result['prompts'])}"], "BLOCKED"),
    ], result)


if __name__ == "__main__":
    main()
