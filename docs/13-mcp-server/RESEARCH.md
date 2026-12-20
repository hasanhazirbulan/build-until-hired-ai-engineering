# Research — MCP

1. [Official Python SDK v1 docs](https://py.sdk.modelcontextprotocol.io/v1/) — inspect FastMCP, ClientSession and stdio examples. **Question:** Why pin SDK major version? **Answer:** The v2 interface differs; a tested dependency contract keeps the tutorial reproducible.
2. [Model Context Protocol specification](https://modelcontextprotocol.io/specification/) — compare tools, resources and prompts. **Question:** Is a resource the same as a tool? **Answer:** Resources supply context; tools are caller-invoked operations.
3. [Python SDK migration guide](https://py.sdk.modelcontextprotocol.io/migration/) — check how server/client APIs differ between v1 and v2. **Question:** Should we upgrade automatically? **Answer:** No, verify protocol and host compatibility under a new version first.

Practice: inspect the schemas returned by list_tools, then compare direct registry invocation with a JSON-RPC call through a separate process.
