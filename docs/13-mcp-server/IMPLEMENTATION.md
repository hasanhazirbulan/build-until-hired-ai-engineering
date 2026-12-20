# Implementation — BridgeKit

1. Install SDK v1 requirements and run the real client. Inspect initialization and tool/resource/prompt lists.
2. Trace dataset_profile from its MCP decorator through the dataset ID allowlist to Day 01.
3. Compare tool result from direct Python invocation with its structuredContent in the MCP client.
4. Request the three resources and two prompts. Inspect their MIME types and content.
5. Send a traversal string and an invalid SQL report. Confirm isError, then run a good call again.
6. Add another read-only capability only after writing schema and failure tests. Re-run discovery and compatibility checks.

MVP: genuine stdio protocol, five tools, three resources, two prompts, synthetic fixtures, actual subprocess client, integration verification. Network transport and third-party host installation are explicitly out of scope.
