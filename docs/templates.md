# Templates & Features Handbook

Genai4E supports **four project kinds**. Whether you are calling an LLM from an existing backend or shipping a full agent inside Kubernetes, every project shares the same governance engine: budgets, rate limits, smart models, traces, tool approvals, audit logs, and compliance reports.

---

## Project Kinds at a Glance

| Kind | Portal label | Requires Kubernetes Apps? | What Genai4E provisions for you | Starter example |
|---|---|---|---|---|
| **`access`** | AI access | No (works everywhere) | OpenAI-compatible `/v1/projects/{slug}` endpoint, limits, budgets, traces, Tools tab | [01-chatbot](../examples/01-chatbot/) · [04-governance](../examples/04-governance/) |
| **`mcp`** | MCP server | Yes (`apps.enabled=true`) | Git repo with FastMCP starter, rootless CI build, isolated namespace, `/apps/{slug}/mcp` endpoint | [02-mcp-server](../examples/02-mcp-server/) |
| **`rag`** | Knowledge search (RAG) | Yes (`apps.enabled=true`) | Everything in `mcp` **plus** a private Postgres + `pgvector` database and standard `search` tool | [03-rag](../examples/03-rag/) |
| **`agent`** | Autonomous agent | Yes (`apps.enabled=true`) | Everything in `mcp` **plus** `agent.yaml`, `ask` contract, private runs/memory DB, Runs viewer & pause switch | [05-agent](../examples/05-agent/) |

---

## How Every Genai4E Feature Works with Each Template

Use this matrix to see how platform capabilities combine with each project kind:

| Genai4E Feature | `access` | `mcp` | `rag` | `agent` |
|---|---|---|---|---|
| **OpenAI-compatible `/v1` API** | Primary interface | Available via injected `OPENAI_BASE_URL` | Used for embeddings (`EMBEDDING_MODEL`) | Used for reasoning loop (`agent.yaml: model`) |
| **Smart models (fallback & split)** | Pick alias in project models | Pick alias in project models | N/A (uses embeddings model) | Set `model: <smart-alias>` in `agent.yaml` |
| **Rate limits, daily caps & budget hard stop** | Enforced on every `/v1` call | Enforced on any LLM call made by the server | Enforced on embedding & query calls | Enforced on every reasoning step + per-run ceilings |
| **Activity traces & feedback** | Every chat/embedding logged + `/feedback` | Tool calls + any nested LLM calls traced | Every `search` & embedding traced | Full multi-step run tree linked via `x-genai4e-run` |
| **Workspace Tool Connectors & Catalog** | Pick approved tools on **Tools** tab | Can call other approved tools + **publish itself** to catalog | Can **publish `search`** (read-only) to catalog | Auto-discovers all tools picked on **Tools** tab |
| **Per-user OAuth 2.0 + Argument Guardrails + HITL** | Enforced on `/mcp/{slug}/{server}` | Enforced when calling downstream tools | Enforced when calling downstream tools | Enforced transparently on every tool call the agent makes |
| **Private `pgvector` database** | — | — | Provisioned automatically (`DATABASE_URL`) | Provisioned automatically (`DATABASE_URL`) for runs & per-user memory |
| **Compliance report & AI Inventory** | Purpose, risk, data categories, models, limits | All of `access` + published tools & callers | All of `access` + indexed corpus & callers | All of `access` + picked tools, guardrails, HITL rules & runs |

---

## 1. AI Access (`access`)

Best when you already have an application, script, notebook, or third-party tool and want governed access to AI models and approved MCP tools.

### Setup & Usage
1. Open **Projects → New project**, choose **AI access**, pick one or more enabled models (or smart models), fill in **Purpose**, **Risk level**, and **Data categories** for the AI Inventory.
2. Create a personal key under **Profile (bottom-left) → Developer → Create key** (or attach your existing personal key to the project).
3. Point any OpenAI SDK at `https://<your-host>/v1/projects/<slug>`:
   ```python
   from openai import OpenAI

   client = OpenAI(
       base_url="https://ai.example.com/v1/projects/support-bot",
       api_key="gk_...",
   )
   resp = client.chat.completions.create(
       model="always-on",  # works with any standard or smart model enabled in the project
       messages=[{"role": "user", "content": "Summarize today's incident."}],
       extra_headers={"x-genai4e-user": "user-42", "x-genai4e-app": "helpdesk-web"},
   )
   ```
4. **Add governance controls:**
   - **Settings → Limits & budget:** Set requests/min, tokens/min, daily token cap, and monthly USD budget (with optional **Pause AI when budget is reached** hard stop).
   - **Settings → Privacy:** Choose trace capture mode (`Metadata only`, `Inputs & outputs`, or `Off`) and whether to hash `x-genai4e-user` identifiers before storage.
   - **Tools tab:** Pick approved company tools (or [workspace connectors](tool-connectors.md)) and configure per-tool argument guardrails and human approvals.

Full reference: [AI Endpoint Reference](api-ai.md) · Sample: [examples/01-chatbot](../examples/01-chatbot/).

---

## 2. MCP Tool Server (`mcp`)

Turn any internal API, business calculator, or workflow action into a governed MCP server that other teams, coding agents, and autonomous agents can safely call.

### Template Layout

When you create an **MCP server** project (via Portal or [Platform MCP](coding-agents.md)), Genai4E initializes a Git repository with:

```text
<project-slug>/
├── genai4e.yaml              # Platform contract (port, path, size, non-secret env)
├── server.py                 # FastMCP server exposing /mcp and /healthz
├── requirements.txt          # Exact pinned Python packages (name==x.y.z)
├── tests/
│   └── test_server.py        # FastMCP in-memory unit tests (run automatically by CI)
├── ci/                       # Platform-managed rootless build scripts (keep intact)
├── AGENTS.md                 # Instructions for coding agents editing this repo
└── .agents/skills/genai4e-mcp/
    ├── SKILL.md              # Template rules & best practices
    └── scripts/preflight.py  # Local validator to run before git push
```

### `genai4e.yaml` Contract

```yaml
kind: mcp
port: 8080
path: /mcp
size: S   # S (small) | M (medium) | L (large)
env:
  # Optional non-secret configuration only! Never put API keys or passwords here.
  DEFAULT_CURRENCY: USD
```

### Writing Tools Properly

Use FastMCP annotations (`readOnlyHint`, `destructiveHint`) accurately — Genai4E uses them to pick safe defaults when projects add your server:

```python
from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse
import os

mcp = FastMCP("rate-lookup")

@mcp.tool(annotations={"readOnlyHint": True})
def get_savings_rate(tier: str) -> dict:
    """Return today's published savings interest rate for a tier (standard, plus, premier)."""
    rates = {"standard": 3.50, "plus": 4.15, "premier": 4.65}
    rate = rates.get(tier.strip().lower())
    if rate is None:
        return {"found": False, "tiers": sorted(rates)}
    return {"found": True, "tier": tier.lower(), "apy_percent": rate}

@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(_: Request) -> PlainTextResponse:
    return PlainTextResponse("ok")

if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=int(os.environ.get("PORT", "8080")), path="/mcp")
```

- **Read-only tools (`readOnlyHint: true`)** default to enabled once an admin approves them.
- **State-changing tools (`readOnlyHint: false`)** start switched off in every project until a project owner explicitly enables them (and can also require human approval per call!).
- **Publishing to the company catalog:** Once live and tested, click **Publish to catalog** (or call `request_publish_to_catalog` from your coding agent). After a platform admin approves it, other projects can pick it on their **Tools** tab — and if you later change a tool's description or schema, Genai4E's fingerprint check automatically flags that tool for re-review.

Sample: [examples/02-mcp-server](../examples/02-mcp-server/).

---

## 3. Knowledge Search (`rag`)

Turn company handbooks, policy PDFs, Word docs, Markdown, and HTML into a private, governed semantic search tool with its own isolated `pgvector` database.

> [!NOTE]
> At least one **embeddings model** (e.g., `text-embedding-3-small`) must be enabled by a platform admin before creating a Knowledge Search project.

### Template Layout & `genai4e.yaml`

```yaml
kind: rag
port: 8080
path: /mcp
size: S   # Use M or L for large PDFs or heavy indexing traffic
env:
  EMBEDDING_MODEL: text-embedding-3-small
```

Key files in the starter repo:
- `corpus/` — drop small/stable `.pdf`, `.docx`, `.md`, `.txt`, `.html` files here and `git push` to index automatically on deploy.
- `scripts/upload.py` — upload larger or frequently updated document folders without committing binaries to Git (up to 15 MB per file; unchanged files skipped automatically).
- `rag/chunking.py`, `rag/readers.py`, `rag/ingest.py` — ordinary Python you can customize (chunk sizes, metadata filters like `team` or `region`, extra parsers).

### Standard Knowledge MCP Contract

Every RAG project exposes two sets of tools:

| Tool | Read-only? | Shared when published to catalog? | Purpose |
|---|---|---|---|
| `search(query, top_k, filters)` | Yes | Yes (enabled by default) | Semantic vector search returning ranked passages, scores, and source titles |
| `get_document(document_id)` | Yes | Yes | Fetch full text/metadata of a matched document |
| `list_documents()` | Yes | Yes | List indexed documents and counts |
| `ingest`, `delete_document`, `reset_knowledge` | No | **Never** (stays private to project owners/developers) | Manage corpus content |

> [!WARNING]
> **Changing `EMBEDDING_MODEL`:** Vectors from different embedding models live in incompatible vector spaces. If you switch `EMBEDDING_MODEL`, run `reset_knowledge` and re-index all documents.

Sample: [examples/03-rag](../examples/03-rag/).

---

## 4. Autonomous Agent (`agent`)

Build governed, multi-step AI assistants that reason with your project's models, call approved company tools (including RAG knowledge bases and [Workspace Connectors](tool-connectors.md)), remember per-user notes in a private database, and respect strict per-run cost and step ceilings.

### Template Layout

```text
<agent-slug>/
├── genai4e.yaml               # kind: agent, port: 8080, path: /mcp, size: S
├── agent.yaml                 # Primary customization file (instructions, model, tools, memory)
├── server.py                  # FastMCP server exposing the standard `ask` tool + /healthz
├── genai4e_agent/
│   └── loop.py                # Plain Python reasoning loop (swap in LangGraph if desired)
├── examples/langgraph.py      # Reference for wiring LangGraph into the same `ask` contract
├── requirements.txt           # Pinned dependencies
└── tests/                     # In-memory unit & contract tests (no live LLM/DB needed)
```

### `agent.yaml` Reference

Most agent behavior changes require editing only `agent.yaml` and pushing to `main`:

```yaml
name: Northwind Operations Assistant

instructions: |
  You are the Northwind Operations Assistant.
  Answer questions clearly and concisely. Always use your approved tools to look up
  live company data rather than guessing, and cite which tool or document each fact came from.
  If a tool call requires human approval or the user needs to connect their workspace account,
  explain the exact next step plainly.

# Must be a chat model (or smart model) alias enabled on this project (Overview -> Models)
model: gpt-4o-mini

# Empty list = automatically discover EVERY approved tool picked on this project's Tools tab.
# Or narrow explicitly by server slug and tool names:
tools:
  - server: company-docs
    tools: [search, get_document]
  - server: google-workspace
    tools: [drive_search_files, gmail_list_messages]

max_steps: 12    # Agent-side cap; Genai4E also enforces project Settings -> Agent runs ceilings
memory: true     # Store per-caller memory notes in this project's private Postgres DB
```

### Standard Agent Contract & Run Governance

1. **Standard `ask` tool:** Every Genai4E agent exposes `ask(question: str, run_id: str | None = None, context: dict | None = None)` so the Portal Playground, other agents, and coding agents can invoke it uniformly.
2. **Signed run context (`x-genai4e-run`):** When Genai4E starts an agent run, it sends a signed `x-genai4e-run` header. The agent template forwards that header on every downstream `/v1` model call and `/mcp` tool call so:
   - Every LLM call and tool call appears together in **Projects → \<agent\> → Runs**.
   - **Per-run ceilings** configured in **Project Settings → Agent runs** (max model calls, max tool calls, max USD cost per run, and max wall-clock deadline) are enforced hard by the platform — preventing runaway loops!
   - **Emergency pause switch:** Project owners or admins can click **Pause agent** on the Agent page to halt new runs immediately without redeploying.
3. **Works seamlessly with Workspace Connectors:** When an agent calls a tool backed by per-user OAuth 2.0 (e.g., Google Drive) or HITL approval (e.g., `gmail_send_message`), Genai4E applies the **end user's** identity, argument guardrails, and approval policy automatically — the agent never sees OAuth tokens or secrets.

Sample: [examples/05-agent](../examples/05-agent/).

---

## Platform App Rules & Pre-Flight Checklist

Every Kubernetes app (`mcp`, `rag`, `agent`) runs inside a hardened, isolated namespace. Before pushing to `main`, run the repo's local validator (`python .agents/skills/genai4e-<kind>/scripts/preflight.py`) or call `validate_deployment_config` via [Platform MCP](coding-agents.md).

| Rule | Why & What to do |
|---|---|
| **No `Dockerfile`** | Genai4E builds rootless container images automatically with `crane` from `requirements.txt` and your source code. Do not add a `Dockerfile` or Kubernetes manifests. |
| **Pin `requirements.txt`** | Use exact PyPI versions (`fastmcp==2.14.7`, `httpx==0.28.1`). Editable (`-e`) and URL (`git+`, `https://`) installs are rejected. |
| **Read-only root filesystem** | Containers run non-root with `readOnlyRootFilesystem: true`. Only `/tmp` is writable at runtime. Persist durable data in `DATABASE_URL` (`rag`/`agent`), never local files. |
| **Keep `/healthz` and `/mcp`** | Kubernetes liveness/readiness probes hit `GET /healthz`. Bind to `0.0.0.0` on `int(os.environ.get("PORT", "8080"))`. |
| **Never override reserved env vars** | Do not set `GENAI4E_*`, `OPENAI_*`, `DATABASE_URL`, `KUBERNETES_*`, `PORT`, `HOME`, `PATH`, `PYTHONPATH`, or `PYTHONUNBUFFERED` in `genai4e.yaml`. Genai4E injects them automatically. |
| **Zero secrets in Git** | Never commit `gk_...`, `sk-...`, `AIza...`, passwords, or private keys. Use injected `OPENAI_API_KEY` / `OPENAI_BASE_URL` for LLMs and `GENAI4E_MCP_URL` for tools. |
| **No direct outbound internet** | Default `NetworkPolicy` blocks app pods from reaching external internet endpoints directly. Route all LLM traffic through `OPENAI_BASE_URL` and all external SaaS/API calls through approved MCP servers at `GENAI4E_MCP_URL`. |
| **Rollout safety** | CI runs `pytest -q` first. If tests fail or new pods don't pass `/healthz`, the deployment is aborted and the previous working version stays live automatically. |

### Environment Variables Injected Automatically by Genai4E

| Variable | Injected into | Purpose |
|---|---|---|
| `PORT` | `mcp`, `rag`, `agent` | Port from `genai4e.yaml` (default `8080`) |
| `OPENAI_BASE_URL` | `mcp`, `rag`, `agent` | Internal URL to this project's `/v1/projects/{slug}` AI endpoint |
| `OPENAI_API_KEY` | `mcp`, `rag`, `agent` | Short-lived internal service credential scoped strictly to this project |
| `GENAI4E_MCP_URL` | `mcp`, `rag`, `agent` | Internal URL to this project's `/mcp/{slug}` tool gateway |
| `DATABASE_URL` | `rag`, `agent` | Connection string to this project's private Postgres / `pgvector` database |
