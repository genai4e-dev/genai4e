# Enterprise Tool Connectors, OAuth & Guardrails

Genai4E lets enterprises connect SaaS tools and internal systems **once**, govern them centrally, and expose them safely to every project, coding agent, and autonomous agent — without handing raw API tokens to developers or routing company data through third-party SaaS middleware.

---

## Three Ways to Connect Tools

| Tier | How it runs | Supported tools | Data flow |
|---|---|---|---|
| **Tier 1: Self-Hosted First-Party Connectors** | Stateless, zero-secret MCP pods inside your Genai4E Kubernetes cluster (`genai4e-apps-mcp`) | **Google Workspace** (Drive, Docs, Sheets, Calendar, Gmail), **Microsoft 365** (Outlook, OneDrive/SharePoint, Calendar), **Slack** | Your cluster ↔ Google / Microsoft / Slack directly. **Zero third-party middleware.** |
| **Tier 2: Hosted Native MCP Servers** | Official vendor Streamable HTTP MCP endpoints | **Atlassian Cloud** (Jira & Confluence), **GitHub**, **Notion**, **Linear** | Your cluster ↔ Vendor official MCP endpoint via Genai4E's `/mcp` gateway. |
| **Tier 3: Custom & Internal MCP Servers** | Any Streamable HTTP / SSE MCP server (or an `mcp` / `rag` / `agent` app built on Genai4E) | Internal ERP, CRM, SQL warehouses, ticketing, custom Python FastMCP servers | Stays completely inside your network. |

---

## Step 1: Enable Self-Hosted Connectors *(Tier 1, Kubernetes Only)*

If you want to connect **Google Workspace**, **Microsoft 365**, or **Slack**, turn on the connector pods you need via Helm:

```bash
helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
  --version 0.9.2 \
  -n genai4e --reuse-values \
  --set connectors.gworkspace.enabled=true \
  --set connectors.m365.enabled=true \
  --set connectors.slack.enabled=true
```

Verify the pods are healthy:

```bash
kubectl -n genai4e-apps-mcp get pods
```

Each self-hosted connector pod holds **zero stored secrets** — the Genai4E MCP Gateway decrypts the caller's short-lived OAuth access token in memory and attaches it per request.

---

## Step 2: Connect a Workspace Tool (Admin)

1. Sign in as a platform admin and open **Tools → Connect a workspace tool**.
2. Pick a curated preset from the gallery (or **Custom MCP server**).
   - For self-hosted presets, the internal cluster URL is pre-filled (e.g., `http://connector-gworkspace.genai4e-apps-mcp.svc.cluster.local/mcp`).
   - For hosted presets (e.g., Atlassian `https://mcp.atlassian.com/v2/mcp`, GitHub `https://api.githubcopilot.com/mcp/`), the official URL and default scopes are pre-filled.
3. Choose the **authentication mode**:

| Auth mode | Best for | How credentials work |
|---|---|---|
| **Per-user OAuth 2.0 + PKCE (`oauth_user`)** *(Recommended)* | Company-wide Google Workspace, M365, Atlassian, Slack, GitHub | Each employee signs in once with their own account. Tools execute strictly with **that person's** permissions. |
| **OAuth Client Credentials (`oauth_client_credentials`)** | Shared service-account integrations | App-to-app token refreshed automatically by Genai4E. |
| **Static header / API token (`static_header`)** | Fast POCs, internal APIs, Slack Bot tokens (`xoxb-...`), Atlassian email+token | Single encrypted header stored under your KEK; never exposed to callers. |

4. **Register the OAuth callback URL** with your identity/SaaS provider (required for `oauth_user`):
   ```text
   https://<your-genai4e-host>/api/oauth/callback
   ```
   Copy the exact callback URL shown in the Genai4E form into your Google Cloud OAuth 2.0 Web Client, Microsoft Entra ID App Registration, Atlassian 3LO App, Slack App, or GitHub OAuth App, then paste the **Client ID** and **Client Secret** into Genai4E.

5. **Review & approve tools:** Genai4E probes the server and lists every tool with its `readOnlyHint` and description:
   - Approve safe read-only tools (e.g., `drive_search_files`, `calendar_list_events`, `gmail_list_messages`).
   - Leave high-impact write tools (e.g., `gmail_send_message`, `slack_post_message`) off unless needed — and enforce guardrails + human approval when enabled!

> [!TIP]
> **Self-service tool requests:** Non-admin developers can open **Tools → Request a tool** to ask for a new workspace connector or custom MCP server with a business justification. Platform admins review and approve requests from the **Tools** queue — one click pre-fills the connector wizard.

---

## Step 3: Employees Connect Their Personal Account (Per-User OAuth)

For any connector configured with **Per-user OAuth 2.0**:

1. Each employee opens **Profile (bottom-left) → Developer → Connected workspace tools** (or clicks the link when prompted).
2. Click **Connect** next to the tool (e.g., Google Workspace) and complete the standard OAuth consent screen.
3. Genai4E encrypts their refresh and access tokens with your master KEK and refreshes expired access tokens transparently before forwarding tool calls.
4. **Automatic offboarding:** When an admin deactivates a user in Genai4E (or removes them via SSO), **all of their stored OAuth tokens are revoked and deleted immediately**.

> [!NOTE]
> If a developer or agent calls a per-user OAuth tool before connecting their account, the MCP Gateway returns JSON-RPC error code **`-32001`** with a plain-English message and the exact Portal connect URL — no silent failure and no HTTP 401 redirect loops.

---

## Step 4: Per-Project Argument Guardrails & Human-in-the-Loop (HITL) Approvals

Enabling a tool on a project (**Projects → \<project\> → Tools**) doesn't have to be all-or-nothing. Click **Configure rules** next to any tool to attach **argument guardrails** and **human approval**:

### Supported Argument Guardrails

Guardrails are evaluated **inside the Genai4E MCP Gateway** before the request ever reaches the upstream connector or SaaS API:

| Constraint | Type | Example | What it enforces |
|---|---|---|---|
| **`allowed_domains`** | `string[]` | `["northwind.com", "partners.northwind.com"]` | Restricts email addresses or URLs in that argument (e.g., `to`, `cc`, `url`) to approved domains only — prevents data exfiltration to external domains! |
| **`allowed_values`** | `string[]` | `["#ops-alerts", "#eng-triage"]` | Strict allowlist of exact values (e.g., Slack channels, Jira project keys). |
| **`pattern`** | Regex string | `^OPS-[0-9]{1,6}$` | Argument must match the regular expression (e.g., ticket ID format). |
| **`max_length`** | Integer | `2000` | Prevents oversized payloads or runaway text generation. |

Example policy on `gmail_send_message`:
```json
{
  "require_approval": true,
  "param_constraints": {
    "to": {
      "allowed_domains": ["northwind.com"]
    },
    "subject": {
      "max_length": 140
    },
    "body": {
      "max_length": 4000
    }
  }
}
```

### Human-in-the-Loop (HITL) Approvals

When **`Require human approval before running`** (`require_approval: true`) is ticked on a tool (for example `gmail_send_message` or `jira_create_issue`):

1. An agent or coding assistant attempts to call the tool.
2. The gateway validates all argument guardrails first (invalid arguments are rejected immediately without bothering approvers).
3. If guardrails pass, the gateway pauses execution, creates a **pending approval** bound to the **exact SHA-256 hash of the tool name + arguments**, and returns JSON-RPC error **`-32002`** with the `approval_id` and Portal link.
4. A **project owner** or **platform admin** opens **Approvals** (or **Projects → \<project\> → Approvals**), reviews who requested it, the exact arguments, and clicks **Approve** or **Reject** (with an optional note).
5. The agent retries the exact same tool call — the gateway consumes the **single-use approval** atomically and executes the tool! If even one character of the arguments changed, the approval does not match and is rejected.
6. Pending approvals automatically expire after **15 minutes** if untouched, and every request, decision, and execution is sealed into the HMAC audit chain.

---

## Compliance & Audit Visibility

- **AI Inventory (`Audit & Evidence → AI Inventory`):** Automatically includes connected workspace tools, authentication modes (`oauth_user` vs `static_header`), guardrail counts, and HITL-gated tools per project.
- **Tool call ledger (`Projects → <project> → Tools`):** Records caller, tool name, server, duration, outcome (`ok`, `denied`, `guardrail_blocked`, `approval_required`, `oauth_required`), and run ID — never storing raw OAuth tokens or secrets.
- **Compliance report:** Every project's printable Compliance Report lists approved tools, guardrails, and approval policies alongside models, budgets, and risk classification.

See [Example 6: Workspace Tool Connectors, Guardrails & HITL](../examples/06-workspace-tools/) for a hands-on walkthrough.
