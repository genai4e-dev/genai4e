# Tool Endpoint Reference (`/mcp`)

Every project can call approved MCP tool servers through one governed Streamable HTTP proxy:

```text
https://<your-host>/mcp/<project>/<server>
```

The Portal also provides copy-paste setup snippets on **Projects → \<project\> → Tools → Connect a coding agent or app**.

---

## Endpoints

| Method & Path | Purpose |
|---|---|
| `GET /mcp/<project>` | Discovery endpoint returning the servers and approved tool names picked by `<project>` (used automatically by agents and clients) |
| `POST /mcp/<project>/<server>` | Streamable HTTP MCP endpoint for a catalog server or workspace connector picked by `<project>` |
| `POST /apps/<project>/mcp` | Direct governed endpoint for a Kubernetes app project (`mcp`, `rag`, or `agent`) for its own members |
| `POST /mcp/_platform` | Built-in **Genai4E Platform MCP server** for coding agents (requires a `manage`-scoped key — see [Coding Agents](coding-agents.md)) |

---

## Authentication & Permissions

- Send your personal Genai4E key in `Authorization: Bearer gk_...` (create keys under **Profile → Developer**).
- You must be an **owner** or **developer** of `<project>` to call tools on `/mcp/<project>/<server>`.
- Only tools that are **both** approved by a platform admin **and** switched on in `<project>` appear in `tools/list` and are callable via `tools/call`.
- When an agent calls a tool during a run, it forwards the platform-signed `x-genai4e-run` header so tool calls are linked to the run's trace and counted toward per-run ceilings.

---

## What the Gateway Enforces

1. **Tool filtering & fingerprint verification:** `tools/list` is rewritten to hide unapproved, changed (fingerprint-mismatched), or disabled tools.
2. **Argument guardrails:** Before forwarding `tools/call`, the gateway validates arguments against any per-project constraints (`allowed_domains`, `allowed_values`, `pattern`, `max_length`). Blocked calls never reach the upstream server.
3. **Human-in-the-loop (HITL) approvals:** If `require_approval` is enabled for that tool, the gateway checks for a matching single-use approval bound to the SHA-256 hash of `(project, server, tool, canonical_arguments)`. If none exists, it creates a pending request and returns `-32002`.
4. **Credential injection (zero secrets to callers):** For `oauth_user` connectors, the gateway attaches (and refreshes if needed) the **caller's** personal OAuth access token. For `static_header` / `oauth_client_credentials` servers, it attaches the encrypted server credential. Callers never see upstream tokens.
5. **Audit & call ledger:** Every call logs who called which tool, when, how long it took, and its outcome (`ok`, `denied`, `guardrail_blocked`, `approval_required`, `oauth_required`, `upstream_error`).

---

## JSON-RPC Error Codes

To avoid triggering unwanted browser OAuth redirect loops in MCP clients, policy refusals and action-required responses return **HTTP `200`** with standard JSON-RPC error objects (authentication failures return HTTP `401`; oversized/malformed messages return HTTP `400`/`413`):

| JSON-RPC `code` | Meaning | How clients / agents should handle it |
|---|---|---|
| **`-32001`** | **Personal OAuth account not connected** (or refresh token revoked) | Show the plain-English message and Portal URL from `error.message` so the user connects their account under **Profile → Developer → Connected workspace tools**, then retry. |
| **`-32002`** | **Human approval required (HITL)** | Show the pending approval details and Portal URL from `error.message`. Once a project owner or admin approves it, retry the **exact same tool call with identical arguments** within 15 minutes. |
| **`-32602`** | **Invalid params / Argument guardrail blocked** | Read `error.message` (explains which argument violated `allowed_domains`, `allowed_values`, `pattern`, or `max_length`) and adjust arguments. |
| **`-32601`** | **Tool not allowed or method not supported** | The tool is not approved or not switched on in this project's **Tools** tab. |
| **`-32020`** | **Header mismatch** | Mirrored MCP headers (`Mcp-Name` / `Mcp-Param-*`) do not match the JSON-RPC body. |
| **`-32700` / `-32600`** | **Parse error / Invalid request** | Body is invalid JSON, a JSON-RPC batch (not supported), or exceeds the 4 MB message limit. |

---

## Calling a Tool from Python (`fastmcp`)

```python
import asyncio, os
from fastmcp import Client

async def main():
    url = f"{os.environ['GENAI4E_URL']}/mcp/{os.environ['GENAI4E_PROJECT']}/office-helper"
    async with Client(url, auth=os.environ["GENAI4E_KEY"]) as client:
        tools = await client.list_tools()
        print("Allowed tools:", [t.name for t in tools])
        res = await client.call_tool("find_office", {"city": "London"})
        print("Result:", res.data)

asyncio.run(main())
```

See [Example 2: MCP Server](../examples/02-mcp-server/) and [Example 6: Workspace Tool Connectors](../examples/06-workspace-tools/) for complete runnable scripts.
