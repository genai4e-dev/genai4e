# Tool endpoint reference (MCP)

Every MCP server a project has picked is reachable at:

```
https://<your-host>/mcp/<project>/<server>
```

`<server>` is the server's **Address in projects**, shown in **Tools** (the tool catalog). Authenticate with a
Genai4E key: `Authorization: Bearer gk_…`. Any MCP client that speaks Streamable HTTP works,
including Claude Code, the MCP SDKs and FastMCP.

`GET https://<your-host>/mcp/<project>` lists the servers and tools the project has picked, for
agents that discover their tools.

## What Genai4E does on each call

- **Checks the caller** exactly as for AI requests: the key's owner must be an owner or developer
  of the project.
- **Filters `tools/list`** so the client only sees tools that are approved and switched on for this
  project.
- **Checks `tools/call`** against the same list.
- **Relays everything else unchanged**, including streaming responses.
- **Adds the server's own credential** if an admin stored one. Your `Authorization` header, cookies
  and forwarding headers are never passed on.
- **Records the call:** who, which tool, how long, success or error. Arguments and results are never
  stored in these records.
- **Limits** calls per minute and open streams per project.

## MCP versions

Both Streamable HTTP versions pass through: the 2025 versions with their handshake and session, and
the stateless 2026-07-28 version. Sessions are tied to the project, key and server they started
with.

## Refusals

When a tool isn't allowed, Genai4E answers with a JSON-RPC error and HTTP 200, never 401 or 403.
That's on purpose: many clients start a sign-in flow on a 401 or 403, which wouldn't help.
