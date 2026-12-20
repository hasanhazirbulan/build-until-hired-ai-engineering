# Theory — Model Context Protocol

MCP standardizes how an AI host discovers and invokes external capabilities. A host coordinates the model and one or more clients. A client speaks the protocol to a server that owns a capability. BridgeKit uses the MCP Python SDK v1 over stdio: the host starts a server subprocess and exchanges protocol messages over stdin/stdout.

| Primitive | Role | BridgeKit example |
| --- | --- | --- |
| Tools | Callable operations | dataset_profile |
| Resources | Context identified by URI | bridgekit://schemas/customers |
| Prompts | Reusable message templates | inspect_dataset |

The server does not itself require a model. Tool annotations are hints, not enforcement. Dataset identifiers are mapped to fixed files and SQL/report execution is bounded. Logs belong on stderr; arbitrary stdout output corrupts stdio protocol messages.

Remote deployment introduces new responsibilities (identity, access control, rate limiting, transport security and data isolation). Local stdio is not a substitute for those requirements.
