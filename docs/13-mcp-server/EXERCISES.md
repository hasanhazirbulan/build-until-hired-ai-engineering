# Exercises — with answers and explanations

## 1. Identify protocol primitives
Classify customer schema, statistics, and inspect_dataset.

**Answer:** Customer schema is a resource (context by URI). statistics is a tool (an operation). inspect_dataset is a prompt (a reusable host instruction).

## 2. Prevent path traversal
Why accept "customers" and not a CSV path?

**Answer:** The server maps a small literal ID set to known files. A caller cannot choose ../secret or /etc/passwd, removing arbitrary path access from the interface.

## 3. Separate protocol from application
Can the MCP server return a result without an LLM?

**Answer:** Yes. The server owns capabilities, not language generation. A Python client can discover and call them directly.

## 4. Handle stdout
Why not print debugging messages from server.py?

**Answer:** stdout carries JSON-RPC messages in stdio transport. Unstructured output can break the client; log to stderr instead.

## 5. Network migration
What changes for a shared HTTP MCP server?

**Answer:** Add authentication, authorization, TLS, tenant isolation, rate limits, logging/privacy policy and load/cancellation tests. Read-only hints do not replace these controls.
