# Security

How Genai4E protects your data, in short. For a detailed review, [book a call](https://genai4e.com/#demo).

## Your data stays with you

- Everything runs in your network. **No telemetry, no phone-home**: outbound connections go only
  to the AI providers you connect and the MCP servers you register.
- Licenses are checked offline.
- Prompt and answer text is kept only when a project's capture setting says so, for 30, 90 or 365
  days. Viewers only ever see numbers.

## Secrets

- Provider keys and MCP server credentials are encrypted (AES-256-GCM) with a key-encryption key
  that you back up and keep separate from database backups.
- Genai4E keys are stored only as hashes and shown once, when they're created.
- Keys, passwords and prompt text never appear in logs or the audit log.

## Access

- Single sign-on with OIDC (code flow with PKCE, signed tokens checked for issuer, audience, expiry
  and nonce). Groups map to roles. Password sign-in can be limited to admins as a break-glass account.
- Sign-in settings are changed only by admins in the Portal: every change is tested with a real sign-in
  before it goes live, audited, and the client secret is stored encrypted (never shown again).
  `genai4e-admin sso off` turns company sign-in off from a shell.
- What a key can do is worked out on every request from its owner's current roles, so removing
  someone takes effect at once.

## Audit

- Every change is in an append-only audit log. The database role the platform runs as can't change
  or delete entries.
- Each entry is sealed into a chain with a keyed hash, so a changed or removed entry shows up when
  the seal is checked, in the Portal or from the command line.

## Running apps safely (Kubernetes)

- Each app project gets its own namespace, resource quota and network rules: apps can reach the
  platform's AI and tool endpoints, and the platform can reach them, nothing more by default.
- Pods run non-root, with a read-only file system and no extra capabilities. Teams can't supply
  their own Kubernetes objects.
- Images are assembled without Docker or privileged builders.
- Knowledge bases get a private database each; no app can reach the platform's own database.

## Supply chain

Every image and the Helm chart are signed with cosign by Genai4E's release workflow. See
[how to verify them](../quickstart/kubernetes/README.md#verify-what-you-install).

## Reporting a problem

Email security@genai4e.com. Please don't open a public issue.
