# Coding Agents & Platform MCP (`/mcp/_platform`)

Genai4E includes a built-in **Platform MCP server** at `https://<your-host>/mcp/_platform`. Connect **Claude Code**, **Cursor**, **Windsurf**, **VS Code**, or **Antigravity** once, and you can create governed projects, attach approved tools, validate deployment configs, watch CI rollouts, inspect container logs, and test live tools by chatting in plain English.

---

## Security & Governance Model

Before connecting your coding agent, know what it **can** and **cannot** do:

- **Short-lived personal key (`manage` scope):** You mint a dedicated **Coding agent assistant** key (`gk_...`) under **Profile → Developer** with a strict maximum lifetime of **24 hours**.
- **Live RBAC on every tool call:** Permissions are evaluated on every single request from your current workspace and project roles. If your role changes or you leave a project, the agent loses access immediately.
- **Full audit attribution (`via = agent`):** Every action taken through `/mcp/_platform` is recorded in the tamper-evident audit chain under **your name** with `meta.via = "agent"`.
- **Hard human boundaries:** The Platform MCP server **never** creates or revokes API keys, **never** mints Git tokens, and **never** approves platform-admin governance actions (provider keys, tool catalog approvals, SSO, licenses, or workspace role changes). Those always remain human-only actions inside the Portal.

---

## Step 1: Create a Coding Agent Key (24 h Max)

1. Sign in to the Genai4E Portal.
2. Click your **Profile (bottom-left) → Developer**.
3. Open **Connect your coding agent** and click **Create key**.
4. Choose **Coding agent assistant** (expiry up to 24 hours), give it a label (e.g., `Claude Code laptop`), and copy the `gk_...` key — it is shown only once.

> [!TIP]
> The **Connect your coding agent** card in the Portal generates the exact copy-paste command and URL for your install automatically.

---

## Step 2: Connect Your Coding Agent

Replace `https://<your-host>` with your Genai4E URL (for example `https://ai.company.com`, `https://localhost` on Docker Desktop K8s, or `http://localhost:8080` on the laptop trial) and `<YOUR_MANAGE_KEY>` with your `gk_...` key.

### Claude Code (CLI)

```bash
claude mcp add --transport http genai4e \
  https://<your-host>/mcp/_platform \
  --header "Authorization: Bearer <YOUR_MANAGE_KEY>"
```

Verify the connection:
```bash
claude mcp list
```

### Cursor (`.cursor/mcp.json` or Global `~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "genai4e": {
      "url": "https://<your-host>/mcp/_platform",
      "headers": {
        "Authorization": "Bearer <YOUR_MANAGE_KEY>"
      }
    }
  }
}
```

### Windsurf (`~/.codeium/windsurf/mcp_config.json`)

```json
{
  "mcpServers": {
    "genai4e": {
      "serverUrl": "https://<your-host>/mcp/_platform",
      "headers": {
        "Authorization": "Bearer <YOUR_MANAGE_KEY>"
      }
    }
  }
}
```

### VS Code / GitHub Copilot (`.vscode/mcp.json`)

```json
{
  "servers": {
    "genai4e": {
      "type": "http",
      "url": "https://<your-host>/mcp/_platform",
      "headers": {
        "Authorization": "Bearer ${input:genai4e_manage_key}"
      }
    }
  },
  "inputs": [
    {
      "id": "genai4e_manage_key",
      "type": "promptString",
      "description": "Genai4E Coding Agent Assistant key (gk_...)",
      "password": true
    }
  ]
}
```

### Antigravity / Generic Streamable HTTP MCP Client

Point any MCP client that supports **Streamable HTTP** (`2025-11-25`) to:
- **Endpoint:** `https://<your-host>/mcp/_platform`
- **Header:** `Authorization: Bearer <YOUR_MANAGE_KEY>`

> [!IMPORTANT]
> **Using an internal CA (`tls.mode=internal`, e.g. `https://localhost`)?**
> Node-based coding agents (Claude Code, Cursor, VS Code) check `NODE_EXTRA_CA_CERTS`. Export your cluster's CA certificate (`genai4e-ca.crt`) and set:
> - **macOS / Linux:** `export NODE_EXTRA_CA_CERTS=/path/to/genai4e-ca.crt`
> - **Windows PowerShell:** `$env:NODE_EXTRA_CA_CERTS="C:\path\to\genai4e-ca.crt"`
>
> See [Trusting the Internal CA on Every OS](migration-and-operations.md#trusting-the-internal-ca-on-every-os) for permanent system trust.

---

## Step 3: Install the Public `genai4e-builder` Skill *(Recommended)*

This repository ships an Apache-2.0 coding-agent skill at [`skills/genai4e-builder/SKILL.md`](../skills/genai4e-builder/SKILL.md). Installing it teaches your coding agent to:
- Check `whoami`, `list_models`, and `list_catalog_tools` first
- Run both local pre-flight checks and `validate_deployment_config` **before** every `git push`
- Catch forbidden patterns (Dockerfiles, hardcoded secrets, unpinned packages, reserved env vars) before CI fails
- Explain each step in plain English so even non-technical teammates can ship apps safely

Install it in your local skills directory:

```bash
# Claude Code (user-wide)
mkdir -p ~/.claude/skills/genai4e-builder
cp skills/genai4e-builder/SKILL.md ~/.claude/skills/genai4e-builder/SKILL.md

# Antigravity / Agents spec (user-wide)
mkdir -p ~/.agents/skills/genai4e-builder
cp skills/genai4e-builder/SKILL.md ~/.agents/skills/genai4e-builder/SKILL.md
```

*(Windows PowerShell: use `New-Item -ItemType Directory -Force` and `Copy-Item` with `$HOME\.claude\skills\genai4e-builder\`.)*

> [!TIP]
> Every app repository provisioned by Genai4E (`mcp`, `rag`, `agent`) also includes its own embedded `AGENTS.md`, template-specific `SKILL.md`, and `scripts/preflight.py` — your coding agent discovers them automatically after `git clone`.

---

## All 15 Platform MCP Tools

| Tool | Read-only? | What it does |
|---|---|---|
| `whoami` | Yes | Returns your profile, workspace role, supported app kinds (`access`, `mcp`, `rag`, `agent`), public URL, and Git web URL |
| `list_models` | Yes | Lists enabled workspace model aliases (`chat` and `embeddings`) and providers |
| `list_catalog_tools` | Yes | Lists approved MCP tool servers in the company catalog (slugs, categories, health, approved tool names) |
| `list_projects` | Yes | Lists projects you can view (`slug`, `name`, `kind`, `status`, `models`, your role) |
| `get_project` | Yes | Full details of one project: models, limits, settings, data categories, `/v1` base URL, and picked tool servers |
| `create_project` | No | Creates a new governed project (`access`, `mcp`, `rag`, or `agent`) with metadata, models, budget, and starter Git repo |
| `update_project_models` | No | Adds or removes an enabled model alias on a project you own |
| `pick_project_tools` | No | Attaches an approved catalog server (and specific approved tools) to a project's **Tools** tab |
| `get_app_status` | Yes | Returns Git `clone_url`, CI runs, current deployment, live pods, MCP endpoint, and setup status |
| `get_app_logs` | Yes | Fetches recent container logs (`tail` 1–1000 lines) from an app's newest pods for debugging |
| `trigger_deploy` | No | Triggers a redeploy of the newest (or specific) commit, or retries a failed initial setup (`retry_setup=true`) |
| `request_publish_to_catalog` | No | Submits a request for a platform admin to review and publish your app's MCP server to the company catalog |
| `try_app_tool` | No | Calls your deployed app (`server="_app"`) or any picked catalog server through the playground to list or invoke tools live |
| `get_project_usage` | Yes | Shows recent AI requests, tokens, errors, spend, and budget status (`7d`, `30d`, `month`) |
| `validate_deployment_config` | Yes | Validates `genai4e.yaml`, `agent.yaml`, and `requirements.txt` against Genai4E's exact server-side rules before pushing |

---

## Example Prompts to Try Right Away

### 1. Build & Deploy an MCP Tool Server from Scratch
> *"Check my Genai4E connection, create a new MCP server project called `Northwind Rate Lookup` (low risk, internal data), clone it, add a read-only `get_savings_rate` tool with unit tests, run pre-flight validation, push to main, watch the deployment until it's live, and test `get_savings_rate` with `try_app_tool`."*

### 2. Build a Knowledge Base (RAG) Over Local Docs
> *"Create a Genai4E knowledge search project called `HR Policies` using our enabled embeddings model. Clone it, copy `./handbooks/*.pdf` into `corpus/`, validate `genai4e.yaml`, push, wait for the rollout, and test searching for 'parental leave'."*

### 3. Build an Autonomous Agent Connected to Approved Company Tools
> *"List our approved catalog tools and chat models. Create an agent project called `Support Triage` that uses `gpt-4o-mini` and our `hr-policies` and `google-workspace` tools. Update `agent.yaml` with clear triage instructions, validate config, push, and ask it a sample question live."*

### 4. Debug a Failed Deployment
> *"Check `get_app_status` and `get_app_logs` for my `rate-lookup` project, tell me why the last deployment failed, fix it, run pre-flight and pytest, and redeploy."*

---

## Git Access When Cloning App Repos

When your coding agent clones a newly created app repository, Git asks for credentials:
1. Open **Profile (bottom-left) → Developer → Git access → Create Git token**.
2. Copy the clone command shown on the project page (or configure Git's credential helper once on your machine).
3. Never commit Git tokens or `gk_...` keys into any file in the repo — `validate_deployment_config` and pre-flight checks block them automatically.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `401 Unauthorized` from `/mcp/_platform` | Your key expired (max 24 h) or is a standard project key instead of a **Coding agent assistant (`manage`)** key. Create a new `manage` key under **Profile → Developer**. |
| `UNABLE_TO_VERIFY_LEAF_SIGNATURE` or TLS error | You are using `tls.mode=internal`. Set `NODE_EXTRA_CA_CERTS` (for Node agents) and `SSL_CERT_FILE` (for Python) to your exported `genai4e-ca.crt`. |
| `create_project` says app kind is unavailable | Kubernetes apps (`apps.enabled=true`) are not enabled on this install (for example, on the Docker Compose laptop trial). Only `access` projects are available when apps are off. |
| Agent says a tool isn't in `list_catalog_tools` | Only admin-approved servers appear in the catalog. Request it in **Tools → Request a tool**, or ask your platform admin to connect & approve it first. |
| `git push` fails with self-signed cert error | Trust `genai4e-ca.crt` in Git: `git config --global http.sslCAInfo /path/to/genai4e-ca.crt`. |
