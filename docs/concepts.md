# Core Concepts

The short vocabulary Genai4E uses across the Portal, APIs, and templates.

## Projects (Four Kinds)

Everything you build belongs to a **project**. A project is the unit of governance: it decides who has access, which models and tools may be used, what rate limits and monthly budgets apply, and what appears in compliance reports and the AI inventory.

| Kind | What it is |
|---|---|
| **AI access (`access`)** | An OpenAI-compatible `/v1/projects/{slug}` endpoint and `/mcp/{slug}` tool gateway for your own apps, scripts, and SDKs. |
| **MCP server (`mcp`)** | A Git-backed Python FastMCP tool server built and hosted by Genai4E on Kubernetes, publishable to the company catalog. |
| **Knowledge search (`rag`)** | A hosted search service backed by a private Postgres + `pgvector` database for your documents, exposed as a standard `search` tool. |
| **Autonomous agent (`agent`)** | A hosted reasoning assistant configured in `agent.yaml` that uses approved models and tools, keeps per-user memory, and enforces per-run ceilings. |

See the [Templates & Features Handbook](templates.md) for full details on every project kind.

## People, Roles & Personal Keys

- **Workspace roles:** *Platform admin* (manages providers, models, tool approvals, SSO, licenses, and audit), *Member* (can create projects when allowed and work on assigned projects), *Viewer* (read-only).
- **Project roles:** *Owner* (settings, members, tools, guardrails, HITL approvals), *Developer* (calls models & tools, pushes code to app repos, views traces), *Viewer* (sees dashboards and numbers only — never prompt/answer text).
- **Personal keys (`gk_...`):** Keys belong to a **person**, not a service account. What a key can do is computed live on every request from its owner's current roles, so removing someone revokes access immediately. Manage keys under **Profile (bottom-left) → Developer**.
- **Coding agent assistant keys (`manage` scope):** Short-lived (`≤ 24 h`) personal keys strictly for the [Platform MCP server (`/mcp/_platform`)](coding-agents.md). Every action taken with a `manage` key is recorded under the owner's name with `via = agent`.

## Models & Smart Models

Platform admins connect AI providers (OpenAI, Anthropic, Gemini, or any custom OpenAI-compatible endpoint like Azure OpenAI, Bedrock proxies, vLLM, or Ollama) and switch on models with short aliases (for example `gpt-4o-mini` or `claude-sonnet`).

A **smart model** is an alias backed by a routing rule:
- **Fallback (outage-only):** Tries the primary model first and switches to a backup model only on provider outages or timeouts — never on content refusals and never mid-stream once an answer has started.
- **Traffic split:** Splits requests across models by percentage (for example 90/10 testing).

Costs are always accounted against the actual model that answered.

## Tools, Workspace Connectors, Guardrails & Approvals

- **Tools catalog (`Tools`):** Central registry of approved MCP servers — including **self-hosted workspace connectors** (Google Workspace, Microsoft 365, Slack), **hosted vendor MCP servers** (Atlassian, GitHub, Notion, Linear), custom internal MCP servers, and published Genai4E apps.
- **Two-step approval:** A platform admin reviews and approves each tool before any project can see it. If an upstream server later modifies a tool's description or input schema, Genai4E detects the fingerprint change and pauses that tool for re-review.
- **Per-user OAuth 2.0 + PKCE:** Employees connect their personal SaaS accounts once under **Profile → Developer → Connected workspace tools**. Tools execute strictly with that person's permissions, and tokens are wiped automatically on offboarding.
- **Argument guardrails & HITL approvals:** Project owners can attach per-argument rules (`allowed_domains`, `allowed_values`, `pattern`, `max_length`) and require **human-in-the-loop approval** before high-impact tools execute. See [Enterprise Tool Connectors](tool-connectors.md).

## Usage, Traces & Audit

- **Usage & Cost:** Recorded asynchronously and deduplicated by request ID in Postgres — never lost, never double-counted. Budgets can alert at thresholds and optionally hard-stop requests when reached.
- **Activity & Traces:** Step-by-step traces of AI requests, smart-model fallback attempts, tool calls, and agent runs. Retention is configurable (30, 90, or 365 days), and prompt/answer text is captured only when the project's capture setting allows it.
- **Audit & Evidence:** Every administrative and project mutation (and every coding-agent action) is appended to a tamper-evident HMAC-chained audit log, powering printable **Compliance reports**, the **AI Inventory**, and **Access reviews**.
