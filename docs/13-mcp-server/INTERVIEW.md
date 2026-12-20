# Interview — Questions and model answers

**Q: What is MCP useful for?** It separates hosts from tool implementations through a standard discovery and invocation protocol.

**Q: How does stdio work?** A host starts the server process, and client/server exchange protocol messages over streams. Server logs must stay separate from protocol stdout.

**Q: Tools vs resources vs prompts?** Tools execute operations, resources are addressable context and prompts are reusable message templates.

**Q: How did you secure this local server?** Fixture identifier allowlist, strict argument types, predefined read-only SQL, bounded inputs and no arbitrary shell/file operations. Remote auth is not implemented.

**Q: How do you test MCP?** Start an actual server subprocess, initialize a real session, list capabilities, call each tool and resource, inspect structured output and verify protocol rejection.

**CV practice:** Mention implemented local MCP server, five tools and protocol integration tests after reviewing the code. Do not claim enterprise/remote deployment or third-party host verification.
