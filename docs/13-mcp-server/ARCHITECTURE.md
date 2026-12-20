# Architecture — BridgeKit

```mermaid
sequenceDiagram
    participant C as MCP client
    participant S as stdio server
    participant P as Existing projects
    C->>S: initialize
    S-->>C: capabilities
    C->>S: tools/list
    S-->>C: names and JSON schemas
    C->>S: tools/call dataset_profile
    S->>P: fixed fixture lookup
    P-->>S: profile JSON
    S-->>C: structured result
    C->>S: tools/call ../secret
    S-->>C: isError
```

server.py uses FastMCP decorators for discovery and calls. New algorithms are not copied; existing modules are imported. SDK validation and explicit fixture mappings enforce allowed inputs. ToolPilot registry enforces typed arguments downstream. Resources expose only bundled metadata/schema, never arbitrary filesystem reads. Prompt templates are plain text; the host decides whether to use them. The demo client owns process lifecycle with async context managers.
