# Common mistakes

- Confusing MCP with an agent framework; the server exposes capabilities, not model reasoning.
- Trusting readOnlyHint as a security mechanism.
- Accepting arbitrary file paths or SQL strings from clients.
- Printing diagnostic text on stdout while using stdio.
- Testing only direct Python calls and claiming protocol compatibility.
- Exposing a local demo on a network without authorization, isolation or a threat model.
