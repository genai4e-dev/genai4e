# Example 5: Autonomous Agent (`agent.yaml` + `ask` contract)

A minimal, runnable sample of a Genai4E **Autonomous Agent** project. It illustrates how Genai4E's
`agent` template is structured:

- **`agent.yaml`** holds the agent's instructions, model alias, allowed tools, step limit, and memory flag.
- **`genai4e.yaml`** declares `kind: agent`, port, path, and container size — no Dockerfile or Kubernetes YAML.
- **`server.py`** exposes the standard **`ask(question, run_id, context)`** MCP tool and `/healthz`, routing every model call through `OPENAI_BASE_URL` and propagating the platform-signed `x-genai4e-run` header.
- **`tests/test_agent.py`** validates the contract completely in memory with zero network or database calls.

> **Runs on Kubernetes installs with apps switched on** ([quickstart](../../quickstart/kubernetes/)).
> You can still run the unit tests and start `server.py` locally on any machine.

---

## 1. Test Locally (Zero External Dependencies)

```bash
cd examples/05-agent
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt pytest
pytest -q                                           # 4 passed
```

---

## 2. Deploy as a Genai4E Agent Project

You can do this either in the Portal or directly from your coding agent via [Platform MCP](../../docs/coding-agents.md):

1. Open **Projects → New project**, pick **Autonomous agent (`agent`)**, choose a chat model (or smart model like `always-on`), and leave **Deploy the starter agent now** checked.
2. Open the project's **Tools** tab and pick any approved tools you want the agent to use (for example your [RAG knowledge base](../03-rag/) or a [Workspace Connector](../06-workspace-tools/)).
3. Clone the project's Git repository (get a Git token under **Profile → Developer → Git access**).
4. Edit **`agent.yaml`** to match your instructions, model alias, and optional tool filter, then run pre-flight validation and tests:
   ```bash
   python .agents/skills/genai4e-agent/scripts/preflight.py
   pytest -q
   git add agent.yaml && git commit -m "Configure operations agent" && git push
   ```
5. Open **Projects → \<your-agent\> → Agent** to watch the rollout, try `ask` in the Playground, inspect every step and cost in **Runs**, and configure per-run ceilings under **Settings → Agent runs**.

---

## 3. Using Genai4E Features with This Agent

| Feature | How to enable it |
|---|---|
| **Outage-proof smart model** | Set `model: always-on` (or any smart model enabled on the project) in `agent.yaml`. |
| **Per-run cost & step ceilings** | Open **Settings → Agent runs** and set max model calls, max tool calls, max USD cost per run, and deadline. |
| **Per-user OAuth & HITL approvals** | Pick a workspace connector (e.g., Google Workspace) on the **Tools** tab and attach argument guardrails + `require_approval`. The agent automatically inherits those guardrails with zero code changes! |
| **Emergency stop** | Click **Pause agent** on the project's **Agent** page to block new runs immediately. |
| **Share with other teams** | Click **Publish to catalog** so coding agents and other projects can invoke `ask` via `/mcp`. |

See the [Templates & Features Handbook](../../docs/templates.md#4-autonomous-agent-agent) for the full reference.
