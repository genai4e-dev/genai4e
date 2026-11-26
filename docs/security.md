# Security

How Genai4E protects your credentials, employee data, and AI workloads. For an enterprise architecture review or security questionnaire, [book a call](https://genai4e.com/#demo).

## Your Data Stays Inside Your Network

- **Zero telemetry, zero phone-home:** Genai4E never sends analytics, usage counts, or heartbeat calls anywhere. Outbound connections go solely to the AI providers you connect and the MCP servers or SaaS APIs you explicitly register.
- **Offline license verification:** Licenses are cryptographically signed files checked locally against an embedded public key — air-gapped environments work identically.
- **Configurable trace privacy:** Prompt and response text is stored only when a project's capture setting enables it, with configurable retention (30, 90, or 365 days). Project viewers see metrics only — never prompt or answer text. End-user IDs (`x-genai4e-user`) can be one-way hashed per project.

## Encryption & Secrets Hygiene

- **Envelope encryption (AES-256-GCM):** AI provider keys, MCP server secrets, and per-user OAuth tokens are encrypted at rest with a master Key-Encryption Key (`genai4e-kek`) that you back up separately from your database backups.
- **Hashed Genai4E keys:** Personal `gk_...` keys are stored strictly as SHA-256 hashes and shown once at creation.
- **Zero secrets in logs or Git:** Keys, passwords, OAuth tokens, and prompt bodies never appear in application logs or the audit log. Pre-flight and server-side validation reject accidental secrets before app deployments.
- **Zero-secret self-hosted connectors:** First-party connector pods (Google Workspace, Microsoft 365, Slack) are stateless and hold no credentials on disk or in environment variables — the gateway attaches each caller's short-lived token per request.

## Identity, Access & Tool Governance

- **Single sign-on (OIDC + PKCE):** Signed ID tokens verified for issuer, audience, expiry, and nonce, with IdP group-to-role mapping and break-glass admin password controls.
- **Live authorization:** Every `/v1`, `/mcp`, and `/mcp/_platform` request derives permissions live from the key owner's current workspace and project roles. Removing a user revokes API access and wipes all stored per-user OAuth tokens immediately.
- **Coding agent guardrails (`/mcp/_platform`):** Requires a short-lived (`≤ 24 h`) `manage` key, logs every mutation with `via = agent`, and never exposes key creation/revocation, Git token minting, or admin approvals.
- **Defense-in-depth on tool calls:** Two-step admin tool approval with schema-change fingerprint detection, per-project argument guardrails (`allowed_domains`, `allowed_values`, `pattern`, `max_length`), and single-use hash-bound human-in-the-loop (HITL) approvals.

## Tamper-Evident Audit Chain

- **Append-only database enforcement:** The control-plane database role has `INSERT`-only privileges on `audit_events` (reinforced by a database trigger blocking `UPDATE`, `DELETE`, and `TRUNCATE`).
- **Cryptographic HMAC chain:** Every audit entry is sealed onto the previous entry using keys derived from your KEK. Any modification or deletion surfaces immediately when verified in **Audit & Evidence → Check the seal** or from the CLI.

## Hardened App Execution (Kubernetes)

- Each app project (`mcp`, `rag`, `agent`) runs in its own Kubernetes namespace with a `ResourceQuota` and deny-by-default `NetworkPolicy` (no direct internet egress; apps talk only to the platform's `/v1` and `/mcp` endpoints and their own private database).
- Pods run non-root with `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, and all Linux capabilities dropped. Teams cannot supply raw Kubernetes manifests or Dockerfiles.
- Images are assembled rootlessly using `crane` without a Docker daemon or privileged builders.

## Supply Chain Integrity

Every release image and the Helm chart are signed keyless with **Sigstore Cosign** from Genai4E's release workflow. See [Verify what you install](../quickstart/kubernetes/#verify-what-you-install).

## Reporting a Vulnerability

Email **`security@genai4e.com`** — please do not open a public GitHub issue. See [SECURITY.md](../SECURITY.md).
