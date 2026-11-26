# Architecture

Genai4E runs entirely inside your network. **Zero telemetry and zero phone-home:** outbound connections go only to the AI providers you configure and the external MCP servers or SaaS APIs you explicitly register.

## Components

| Component | Role |
|---|---|
| **Edge** | HTTPS entry point (Traefik with Gateway API on Kubernetes; Caddy in the Laptop Trial) |
| **Portal** | Web UI for admins, developers, reviewers, and auditors |
| **Control plane** | Public API, OpenAI-compatible AI gateway (`/v1`), MCP tool gateway (`/mcp`), Platform MCP server (`/mcp/_platform`), limits, usage accounting, OAuth broker, and audit chain |
| **Postgres** | Authoritative store for projects, people, hashed keys, encrypted secrets (under your KEK), usage records, approval ledger, and append-only audit events |
| **Trace store** | Step-by-step execution traces and feedback (MLflow, used strictly as storage with telemetry disabled) |
| **Single sign-on** | Bundled Keycloak OIDC (`/auth`) or your existing enterprise OIDC provider (Kubernetes) |
| **Git server & CI runner** | Built-in Forgejo Git server and rootless `crane` CI runner for `mcp`, `rag`, and `agent` projects (Kubernetes, `apps.enabled=true`) |
| **Vector & app databases** | Postgres + `pgvector`, provisioned as one isolated private database per `rag` or `agent` project |
| **App namespaces** | One isolated Kubernetes namespace per app project with ResourceQuota, restricted Pod Security, and deny-by-default NetworkPolicies |
| **Self-hosted connectors** | Optional stateless, zero-secret MCP pods in `genai4e-apps-mcp` (Google Workspace, Microsoft 365, Slack) |

## AI Request Flow (`/v1`)

```text
App / SDK / Agent ──► /v1/projects/{project}/chat/completions
  1. Key hash lookup → caller identity → live role check in project
  2. Model allowlist check + in-process rate limits, daily tokens & monthly budget hard stop
  3. Forward to provider (translating format if needed; fallback on outage for smart models)
  4. Stream answer back unchanged with x-genai4e-trace-id header
  5. Async background flush: deduplicated usage record, trace step, and sampled denial audit
```

Steps 1 and 2 run from in-process caches invalidated immediately on configuration changes, keeping warm data-path overhead to a few milliseconds.

## Tool Call Flow (`/mcp`)

```text
Coding Agent / App / Agent ──► /mcp/{project}/{server}
  1. Key hash lookup → caller identity → live project role check
  2. Confirm server & tool are admin-approved (fingerprint verified) and picked by this project
  3. Evaluate per-project argument guardrails (allowed_domains, allowed_values, pattern, max_length)
  4. If require_approval is enabled: check/consume single-use hash-bound human approval (or return -32002)
  5. Resolve credentials:
     - oauth_user: decrypt/refresh caller's personal OAuth token (or return -32001 with connect link)
     - static_header / oauth_client_credentials: attach server credential from KEK-encrypted store
  6. Relay JSON-RPC call to upstream MCP server (or self-hosted connector pod in genai4e-apps-mcp)
  7. Record tool call metadata (caller, tool, duration, outcome, run_id — never secrets or tokens)
```

## Platform MCP Flow (`/mcp/_platform`)

```text
Claude Code / Cursor / Antigravity ──► /mcp/_platform
  1. Validate short-lived (≤ 24 h) personal `manage`-scoped key
  2. Enforce caller's live workspace & project roles (never exposes key minting or admin approvals)
  3. Execute governed platform action (create project, validate config, inspect logs, test tool)
  4. Seal mutation into HMAC audit chain with actor = caller and meta.via = "agent"
```

## Hardened App Execution (Kubernetes)

When a developer pushes to an app repository (`mcp`, `rag`, or `agent`):
1. CI runs `pytest -q` and assembles a rootless OCI image using `crane` (no Docker daemon, no privileged build containers, no user-supplied Dockerfiles).
2. Genai4E renders all Kubernetes manifests itself — teams only supply `genai4e.yaml` (and `agent.yaml` for agents).
3. Pods run as non-root with `readOnlyRootFilesystem: true`, dropped Linux capabilities, per-namespace resource quotas, and `NetworkPolicy` blocking direct internet egress.
4. Failed health checks roll back automatically to the previous healthy revision.

## Operational Simplicity

Genai4E deliberately avoids heavy operational sprawl: **Postgres is the only stateful database** for the control plane — there is no Redis, Kafka, RabbitMQ, or Celery cluster to operate or secure.
