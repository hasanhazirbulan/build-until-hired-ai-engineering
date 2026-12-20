# Day 13 · BridgeKit

**One protocol. Five read-only AI capabilities.** BridgeKit exposes previous projects to MCP-compatible hosts using a real local stdio server. A client discovers tools, context resources and reusable prompts without importing the implementation.

## Project retrospective

**Problem.** ToolPilot capabilities are bound to Python function calls. A different AI host needs a standard discovery and invocation boundary, not copied application code.

**Engineering decision & trade-off.** Use the MCP Python SDK v1 FastMCP server and a genuine stdio client. Limit dataset access to explicit fixture IDs; reuse the existing registry for statistics, SQL and evidence. Local stdio reduces deployment complexity but provides no remote authentication or network service.

**What changed / evidence.** A real subprocess client initializes the session, discovers five tools, three resources and two prompts, calls tools, reads content, and receives a protocol error for an invalid dataset. The integration suite passes 32 protocol scenarios. No model is required.

**What I would do differently today.** Design a versioned contract and compatibility suite across independent MCP hosts before adding a network transport. Measure latency and test malformed clients, cancellation and process lifecycle under load.

## Demo

![BridgeKit real stdio client discovering and invoking tools and blocking traversal](demo.gif)

This GIF replays actual MCP client responses. It is not a screenshot of a third-party AI host.

## What I built

| Capability | Reused implementation |
| --- | --- |
| dataset_profile | Day 01 CSV inspector |
| dataset_validate | Day 02 schema validator |
| statistics | Day 03 math via Day 12 registry |
| sql_report | Day 09 read-only analytics via Day 12 |
| document_search | Day 11 cited retrieval via Day 12 |

Three resources: dataset catalog, customer schema and tool catalog. Two prompts: inspect a dataset, answer with evidence. Read-only annotations advertise intent; the actual restrictions are enforced in code.

## What changed from Day 12

| ToolPilot | BridgeKit |
| --- | --- |
| Python registry and direct execution | Discoverable MCP capabilities with JSON schemas |
| Local Python caller | Separate process, standard stdio transport |
| Tool names known by the agent | Programmatic tool, resource and prompt discovery |

## Run the project

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-bridgekit.txt
python -m examples.bridgekit.client
python -m unittest discover -s tests/bridgekit -v
```

The client starts and stops the server as a subprocess. To launch the server from an MCP host, use `python -m ai_engineering.bridgekit.server` from the repository root. Example host configuration (replace both absolute paths with your own, if the host supports this config shape):

```json
{
  "mcpServers": {
    "bridgekit": {
      "command": "/absolute/path/to/repo/.venv/bin/python",
      "args": ["-m", "ai_engineering.bridgekit.server"],
      "cwd": "/absolute/path/to/repo"
    }
  }
}
```

Host configuration keys vary. Verify the working directory and interpreter rather than assuming every host accepts cwd. Only the bundled Python client was tested here. The SDK is intentionally constrained to 1.x because the 2.x server and client interfaces differ.

## Worked example

| Request | Observed result |
| --- | --- |
| list_tools | 5 tool definitions with input/output schemas |
| list_resources / list_prompts | 3 resources / 2 prompts |
| dataset_profile customers | 4 rows, 1 missing income |
| dataset_profile ../secret | Protocol tool error |
| document_search returns question | Evidence from returns.txt, 30 days |

See [observed client output](evaluation.json) and [test scenarios](TESTING.md).

## Architecture

```mermaid
flowchart LR
    Host[MCP host / client] <-->|JSON-RPC over stdio| MCP[BridgeKit FastMCP]
    MCP --> Tools[Five typed tools]
    MCP --> Resources[Three context resources]
    MCP --> Prompts[Two prompt templates]
    Tools --> Gate[Schema + capability allowlist]
    Gate --> Existing[Days 01/02/03/09/11/12]
    Existing --> Data[Local synthetic fixtures]
```

## What I would improve next

| Improvement | Measurement |
| --- | --- |
| Host compatibility across IDE and desktop clients | Discovery and invocation pass rate |
| Strict versioned typed output schemas | Contract regression tests |
| Authenticated Streamable HTTP deployment | Authorization tests and threat model review |
| Observability and load tests | P50/P95 latency, cancellation and cleanup |

## Study path

| Stage | Materials |
| --- | --- |
| Understand | [Theory](THEORY.md) · [Research](RESEARCH.md) · [Architecture](ARCHITECTURE.md) |
| Practice | [Workbook](WORKBOOK.md) · [Exercises with explained answers](EXERCISES.md) · [Implementation](IMPLEMENTATION.md) |
| Review | [Testing](TESTING.md) · [Common mistakes](COMMON_MISTAKES.md) · [Interview](INTERVIEW.md) · [Daily assessment](DAILY_ASSESSMENT.md) |
