# Example 6: Workspace Tool Connectors, Per-User OAuth, Guardrails & Approvals

See how Genai4E lets enterprises safely connect **Google Workspace**, **Atlassian (Jira & Confluence)**,
**Microsoft 365**, **Slack**, or **GitHub** — enforcing **per-user OAuth 2.0**, **argument guardrails**,
and **human-in-the-loop (HITL) approvals** before high-impact tools ever run.

Full documentation: [Enterprise Tool Connectors, OAuth & Guardrails](../../docs/tool-connectors.md).

---

## What You'll Try

1. **Connect a workspace tool** (Google Workspace self-hosted connector or Atlassian hosted MCP).
2. **Connect your personal account** under **Profile → Developer → Connected workspace tools** (per-user OAuth 2.0 + PKCE).
3. **Attach argument guardrails & HITL approval** (see [`guardrails-example.json`](guardrails-example.json)):
   - Restrict `gmail_send_message.to` to `allowed_domains: ["yourcompany.com"]`
   - Require human approval (`require_approval: true`) before sending mail
4. **Call the tool via `call_governed_tool.py`** and watch Genai4E enforce every policy cleanly:
   - Unconnected OAuth account → JSON-RPC **`-32001`** with exact Portal connect URL
   - External recipient (`outsider@gmail.com`) → JSON-RPC **`-32602`** blocked by `allowed_domains`
   - Internal recipient (`team@yourcompany.com`) → JSON-RPC **`-32002`** queued in **Approvals**, then succeeds once a project owner/admin clicks **Approve** and you retry the exact call!

---

## Step 1: Configure in the Portal

1. *(Kubernetes self-hosted connectors only)* Enable the connector pod via Helm:
   ```bash
   helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
     --version 0.9.2 -n genai4e --reuse-values \
     --set connectors.gworkspace.enabled=true
   ```
2. As a platform admin, open **Tools → Connect a workspace tool**, pick **Google Workspace** (or **Atlassian**), configure OAuth 2.0 (adding `https://<your-host>/api/oauth/callback` to your OAuth app), and approve the tools you want.
3. Open **Projects → \<your-project\> → Tools → Add a tool server**, pick the connector, and click **Configure rules** on a write tool (e.g., `gmail_send_message`) to apply rules like those in [`guardrails-example.json`](guardrails-example.json).
4. Create a personal key under **Profile (bottom-left) → Developer → Create key**.

---

## Step 2: Run the Governed Tool Client

`call_governed_tool.py` uses only the Python standard library (zero extra dependencies) and shows how
any client or agent should handle `-32001` (OAuth required), `-32002` (HITL approval required), and
`-32602` (guardrail blocked):

```bash
cd examples/06-workspace-tools
export GENAI4E_URL=https://localhost                  # or your Genai4E URL
export GENAI4E_KEY=gk_...
export GENAI4E_PROJECT=support-bot
export GENAI4E_SERVER=google-workspace                # catalog server slug

# 1) Try a blocked external recipient (guardrail rejects immediately with -32602):
python call_governed_tool.py gmail_send_message \
  '{"to":"outsider@external.example","subject":"Test","body":"Hello"}'

# 2) Try an allowed internal recipient (returns -32002 and queues an Approval in the Portal):
python call_governed_tool.py gmail_send_message \
  '{"to":"ops@yourcompany.com","subject":"Status","body":"All systems green."}'

# 3) Approve it in Portal -> Approvals (or Projects -> <project> -> Approvals), then re-run command #2!
```

> [!TIP]
> On a Kubernetes install with `tls.mode=internal`, set `export SSL_CERT_FILE=/path/to/genai4e-ca.crt` before running Python scripts. See [Trusting the Internal CA](../../docs/migration-and-operations.md#trusting-the-internal-ca-on-every-os).

---

## Step 3: Verify Audit & Compliance Evidence

- Open **Projects → \<project\> → Tools** to see every outcome (`guardrail_blocked`, `approval_required`, `ok`) recorded in the tool call ledger.
- Open **Audit & Evidence → AI Inventory** to verify the connector, OAuth mode, guardrail counts, and HITL-gated tools appear automatically in your compliance export.
