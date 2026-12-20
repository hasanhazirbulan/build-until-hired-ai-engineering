# Testing — BridgeKit

Run `python -m unittest discover -s tests/bridgekit -v`. One integration test contains 32 named subtests over an actual SDK client session and server subprocess. All passed locally on Python 3.12, MCP SDK 1.29.0.

| Group | Scenarios | Coverage |
| --- | ---: | --- |
| Handshake and discovery | 6 | Server identity, tool list, annotations, schemas, resources, prompts |
| Successful tool calls | 11 | Data row/missing counts, validation, statistics, SQL, evidence and abstention |
| Error handling | 10 | Unknown tool, traversal, absolute path, empty/type/size bounds, raw SQL, invalid limit/query/k |
| Context and prompts | 5 | All three resources, both prompts |

Run `python -m examples.bridgekit.client` for observable output. The CLI shuts down the subprocess. This verifies stdio, not remote transports or third-party hosts. The installed SDK emits a Pydantic settings warning on startup but protocol checks pass. Expand with timeout/cancellation and cross-host tests before network use.
