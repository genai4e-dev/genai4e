# Genai4E

**The self-hosted enterprise AI platform.** Give every team governed access to AI models, enterprise tool connectors, knowledge bases (RAG), and autonomous agents — running entirely inside your own network with zero telemetry and a tamper-evident audit trail.

[![License: Apache-2.0 (Docs & Examples)](https://img.shields.io/badge/Docs%20%26%20Examples-Apache%202.0-blue.svg)](LICENSE)
[![Helm Chart: OCI](https://img.shields.io/badge/Helm%20Chart-oci%3A%2F%2Fghcr.io%2Fgenai4e--dev%2Fcharts%2Fgenai4e-0f1689.svg)](quickstart/kubernetes/)
[![Signed with Cosign](https://img.shields.io/badge/Supply%20Chain-Cosign%20Signed-2ea44f.svg)](quickstart/kubernetes/#verify-what-you-install)
[![Zero Telemetry](https://img.shields.io/badge/Privacy-Zero%20Telemetry-informational.svg)](docs/security.md)

> [!NOTE]
> **What lives in this public repository:** Apache-2.0 setup guides, multi-environment deployment recipes, runnable sample templates, and the public coding-agent skill. Platform container images and the Helm chart are published as signed artifacts from `ghcr.io/genai4e-dev` and run offline with a [license file](docs/licensing.md) (including a **12-month free license** for up to 10 people and 5 projects).

---

## Why Genai4E

- **One OpenAI-compatible AI endpoint per project** — connect OpenAI, Anthropic, Gemini, Azure/Bedrock/vLLM/Ollama, or smart models (automatic outage fallback and traffic splits) with per-project rate limits, daily token caps, and monthly budgets with hard stops.
- **Enterprise Tool Connectors & MCP Gateway** — connect Google Workspace, Atlassian (Jira & Confluence), Microsoft 365, Slack, GitHub, Notion, Linear, or internal MCP servers behind one governed `/mcp` proxy with **per-user OAuth 2.0 + PKCE**, **argument guardrails** (`allowed_domains`, `allowed_values`, regex, max length), and **human-in-the-loop (HITL) approvals**.
- **Built-in App Platform (Kubernetes)** — teams create **MCP tool servers**, **Knowledge bases (RAG)** with private `pgvector` databases, and **Autonomous agents** from Git templates. No Dockerfiles or Kubernetes YAML: CI builds rootless images automatically and deploys into isolated, non-root, read-only namespaces.
- **Build by chatting from your coding agent** — connect Claude Code, Cursor, Windsurf, VS Code, or Antigravity to the **Genai4E Platform MCP server (`/mcp/_platform`)** using a short-lived (`≤ 24 h`) personal key. Every action stays bound to your live permissions and is audited with `via = agent`.
- **Audit-ready from day one** — single sign-on (OIDC + PKCE), HMAC-sealed append-only audit log, compliance reports, AI inventory, and quarterly access reviews. Zero phone-home.

```mermaid
flowchart LR
  User["Developers & Coding Agents<br/>(Claude Code · Cursor · SDKs)"]
  Admin["Platform Admins & Auditors<br/>(Portal · Compliance · Approvals)"]
  subgraph Cluster["Your Network / Kubernetes Cluster (Zero Telemetry)"]
    Edge["HTTPS Edge<br/>(Traefik / Caddy)"]
    CP["Genai4E Control Plane<br/>/v1 AI · /mcp Tools · /mcp/_platform"]
    PG[("Postgres<br/>Usage · Audit Chain")]
    ML[("Trace Store<br/>MLflow")]
    Apps["Isolated App Namespaces<br/>MCP Servers · RAG (pgvector) · Agents"]
    Conn["Self-Hosted Connectors<br/>Google Workspace · M365 · Slack"]
  end
  LLM["AI Providers<br/>(OpenAI · Anthropic · Gemini · Local)"]
  SaaS["Hosted MCP Servers<br/>(Atlassian · GitHub · Notion · Linear)"]

  User --> Edge
  Admin --> Edge
  Edge --> CP
  CP --> PG
  CP --> ML
  CP --> Apps
  CP --> Conn
  CP --> LLM
  CP --> SaaS
```

---

## Choose Your Setup Path

Pick the path that matches your machine or target environment. Every guide includes OS-specific commands (**macOS**, **Windows PowerShell / WSL2**, **Linux**) and exact adjustments when changing machines.

| Environment | Best for | Apps (MCP / RAG / Agents) & SSO | Start time | Guide |
|---|---|---|---|---|
| **Laptop Trial (Docker Compose)** | Exploring the Portal, budgets, traces, smart models & catalog with zero provider keys (includes offline demo model + sample "Acme" company) | Core AI + MCP Gateway | ~2 min | [quickstart/laptop/](quickstart/laptop/) |
| **Local Kubernetes (Docker Desktop / k3s / kind)** | Full platform on one machine: Git, CI, MCP servers, RAG, Agents, Platform MCP & self-hosted connectors | Full platform | ~5 min | [quickstart/kubernetes/#local-single-machine](quickstart/kubernetes/#local-single-machine-installs) |
| **Cloud Kubernetes (AWS EKS / Azure AKS / Google GKE)** | Team pilot or enterprise production with real DNS, TLS (`cert-manager` / BYO cert), SSO, and cloud load balancers | Full platform + HA storage | ~10 min | [quickstart/kubernetes/#cloud-and-enterprise-clusters](quickstart/kubernetes/#cloud-and-enterprise-clusters) |
| **Air-Gapped / Private Registry** | Regulated environments with zero internet egress and mirrored OCI images | Full platform (offline license) | ~15 min | [docs/migration-and-operations.md](docs/migration-and-operations.md#air-gapped-and-private-registry-installs) |

### Quickstart in 3 Steps (Laptop Trial)

1. Request a **free 12-month license** at [genai4e.com/trial](https://genai4e.com/trial) and save it as `quickstart/laptop/license.lic`.
2. Start the stack:
   ```bash
   git clone https://github.com/genai4e-dev/genai4e.git
   cd genai4e/quickstart/laptop
   # copy your license.lic into this folder, then:
   docker compose up -d
   ```
3. Open **http://localhost:8080** and sign in with `admin@example.com` / `demo-password-2026`.

> [!TIP]
> **Switching machines or moving from Laptop Trial to Kubernetes?** See [Migration, Machine Changes & Operations](docs/migration-and-operations.md) for KEK backups, database migration, OS certificate trust, and port-conflict fixes.

---

## Connect Your Coding Agent in 60 Seconds

You can create projects, pick approved tools, validate `genai4e.yaml`, watch deployments, read container logs, and test live tools directly from **Claude Code**, **Cursor**, **Windsurf**, or **Antigravity**:

1. In Genai4E, open **Profile (bottom-left) → Developer → Connect your coding agent**.
2. Click **Create key** → choose **Coding agent assistant** (valid up to 24 hours) and copy the key.
3. Add the Platform MCP server:
   ```bash
   claude mcp add --transport http genai4e \
     https://<your-host>/mcp/_platform \
     --header "Authorization: Bearer gk_..."
   ```
4. *(Optional)* Install the public [`genai4e-builder` agent skill](skills/genai4e-builder/SKILL.md) so your coding agent runs pre-flight checks automatically before every push.

Read the full step-by-step guide (all clients, CA trust, and all 15 tools): **[docs/coding-agents.md](docs/coding-agents.md)**.

---

## Templates & Sample Examples

Genai4E supports **four project kinds**, each with its own governed workflow and runnable examples in this repository:

| Project kind | What you build | Sample in this repo | Complete guide |
|---|---|---|---|
| **AI Access (`access`)** | OpenAI-compatible API endpoint for apps, SDKs, smart models, budgets, traces & feedback | [01-chatbot](examples/01-chatbot/) · [04-governance](examples/04-governance/) | [docs/templates.md#1-ai-access](docs/templates.md#1-ai-access-access) |
| **MCP Server (`mcp`)** | Custom Python FastMCP tool servers (local or Git-deployed) published to the company catalog | [02-mcp-server](examples/02-mcp-server/) | [docs/templates.md#2-mcp-tool-server](docs/templates.md#2-mcp-tool-server-mcp) |
| **Knowledge Search (`rag`)** | Private `pgvector` document search over PDF/Word/Markdown exposed as a standard `search` tool | [03-rag](examples/03-rag/) | [docs/templates.md#3-knowledge-search-rag](docs/templates.md#3-knowledge-search-rag) |
| **Autonomous Agent (`agent`)** | `agent.yaml`-driven reasoning assistant with tool calling, per-user memory, run ceilings & trace view | [05-agent](examples/05-agent/) | [docs/templates.md#4-autonomous-agent](docs/templates.md#4-autonomous-agent-agent) |
| **Workspace Tool Connectors** | Google Workspace, Atlassian, M365, Slack & GitHub with per-user OAuth, guardrails & HITL approvals | [06-workspace-tools](examples/06-workspace-tools/) | [docs/tool-connectors.md](docs/tool-connectors.md) |

---

## Documentation Map

| Guide | What you'll learn |
|---|---|
| [Documentation Index](docs/README.md) | Complete reading paths for platform admins, developers, and security/compliance teams |
| [Core Concepts](docs/concepts.md) | Projects, personal keys, smart models, tool approval flow, audit chain, and roles |
| [Templates & Features Handbook](docs/templates.md) | Deep dive into all 4 project kinds, `genai4e.yaml`, `agent.yaml`, pre-flight rules, and feature integration |
| [Coding Agents & Platform MCP](docs/coding-agents.md) | Connecting Claude Code, Cursor, Windsurf & Antigravity to `/mcp/_platform` + all 15 tools |
| [Enterprise Tool Connectors](docs/tool-connectors.md) | Curated presets, self-hosted connectors, per-user OAuth 2.0, argument guardrails & HITL approvals |
| [Architecture](docs/architecture.md) | Request flow for `/v1`, `/mcp`, `/mcp/_platform`, isolated app namespaces, and scaling |
| [AI Endpoint Reference (`/v1`)](docs/api-ai.md) | Chat, embeddings, streaming, feedback, end-user hashing, headers, and error codes |
| [Tool Endpoint Reference (`/mcp`)](docs/api-tools.md) | MCP gateway protocol, discovery, OAuth (`-32001`) and HITL approval (`-32002`) flows |
| [Migration, Machine Changes & Operations](docs/migration-and-operations.md) | Moving machines, KEK backup/restore, OS CA trust, upgrades, air-gapped mirroring & troubleshooting |
| [Licensing](docs/licensing.md) | Free, Pilot, and Enterprise licenses, offline verification, and renewal without restarts |
| [Security](docs/security.md) | Encryption, RBAC, zero-telemetry guarantee, pod hardening, Cosign verification & disclosure |

---

## Repository Structure

```text
genai4e/
├── quickstart/
│   ├── laptop/              # One-command Docker Compose trial (offline demo model + Acme seed)
│   └── kubernetes/          # Production & local Helm chart install guide (Desktop, k3s, EKS, AKS, GKE)
├── docs/                    # Architecture, templates, coding agents, connectors, API & operations docs
├── skills/
│   └── genai4e-builder/     # Public Apache-2.0 coding-agent skill for /mcp/_platform
└── examples/
    ├── 01-chatbot/          # Streaming OpenAI SDK chatbot + smart model fallback
    ├── 02-mcp-server/       # FastMCP tool server (run locally or deploy from Git)
    ├── 03-rag/              # Knowledge base (RAG) + cited Q&A script
    ├── 04-governance/       # Rate limits, monthly budget hard stop, audit seal & compliance report
    ├── 05-agent/            # Sample Autonomous Agent (agent.yaml + ask contract + unit tests)
    └── 06-workspace-tools/  # Workspace connectors, per-user OAuth, argument guardrails & HITL approvals
```

---

## Support, Security & License

- **Questions or bugs:** [Open an issue](https://github.com/genai4e-dev/genai4e/issues)
- **Security vulnerabilities:** Email `security@genai4e.com` — please do not open a public issue. See [SECURITY.md](SECURITY.md).
- **Talk to us / Pilot & Enterprise:** [genai4e.com](https://genai4e.com/#demo)
- **Repository license:** Examples, templates, skill, and documentation in this repository are licensed under [Apache-2.0](LICENSE). The Genai4E platform images and Helm chart are covered by their own license terms ([docs/licensing.md](docs/licensing.md)).
