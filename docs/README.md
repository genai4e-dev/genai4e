# Genai4E Documentation

Start here to install Genai4E, understand its governance model, build with every template, connect coding agents, and operate reliably across environments.

## Reading Paths by Role

- **Platform Admin / DevOps:** [Laptop Trial](../quickstart/laptop/) → [Kubernetes Install](../quickstart/kubernetes/) → [Enterprise Tool Connectors](tool-connectors.md) → [Migration & Operations](migration-and-operations.md) → [Security](security.md)
- **Developer / AI Builder:** [Core Concepts](concepts.md) → [Templates & Features Handbook](templates.md) → [Coding Agents & Platform MCP](coding-agents.md) → [AI Endpoint Reference](api-ai.md) · [Tool Endpoint Reference](api-tools.md)
- **Security & Compliance:** [Architecture](architecture.md) → [Security](security.md) → [Enterprise Tool Connectors](tool-connectors.md) → [Example 4: Governance in 10 Minutes](../examples/04-governance/)

---

## Complete Documentation Index

### Getting Started & Deployment
- **[Laptop Trial (Docker Compose)](../quickstart/laptop/)** — Two-minute offline evaluation on macOS, Windows, or Linux with sample company "Acme"
- **[Kubernetes Install (Helm)](../quickstart/kubernetes/)** — Local single-machine (Docker Desktop K8s, k3s, kind/minikube) and cloud/enterprise clusters (AWS EKS, Azure AKS, Google GKE)
- **[Core Concepts](concepts.md)** — Projects, personal keys, smart models, tools & connectors, apps, audit chain, and roles

### Building with Templates & Coding Agents
- **[Templates & Features Handbook](templates.md)** — Complete guide to all 4 project kinds (`access`, `mcp`, `rag`, `agent`), `genai4e.yaml`, `agent.yaml`, pre-flight rules, and feature integration matrix
- **[Coding Agents & Platform MCP (`/mcp/_platform`)](coding-agents.md)** — Connect Claude Code, Cursor, Windsurf, VS Code, or Antigravity; install the [`genai4e-builder` skill](../skills/genai4e-builder/SKILL.md); reference for all 15 Platform MCP tools
- **[Enterprise Tool Connectors, OAuth & Guardrails](tool-connectors.md)** — Google Workspace, Atlassian, Microsoft 365, Slack, GitHub, Notion, Linear, per-user OAuth 2.0 + PKCE, argument guardrails, and human-in-the-loop approvals

### API & Architecture References
- **[Architecture](architecture.md)** — Components, `/v1` AI path, `/mcp` tool gateway, `/mcp/_platform`, self-hosted connectors, and isolated app namespaces
- **[AI Endpoint Reference (`/v1`)](api-ai.md)** — OpenAI-compatible chat, streaming, embeddings, feedback, headers, and error codes
- **[Tool Endpoint Reference (`/mcp`)](api-tools.md)** — Streamable HTTP MCP gateway, project discovery, OAuth (`-32001`), guardrails, and HITL approval (`-32002`)

### Operations, Security & Licensing
- **[Migration, Machine Changes & Operations](migration-and-operations.md)** — Trusting internal CAs per OS, switching machines, KEK + DB migration, air-gapped mirroring, and troubleshooting
- **[Security](security.md)** — Encryption, zero-telemetry guarantee, RBAC, audit sealing, pod hardening, and Cosign verification
- **[Licensing](licensing.md)** — Free (12-month), Pilot, and Paid licenses, offline checks, and zero-downtime renewal
