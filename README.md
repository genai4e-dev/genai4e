# Genai4E

**Roll out AI across your company in days, inside your own network.**
Genai4E is a self-hosted platform that gives every team governed access to AI models, and runs
their MCP tools, knowledge search (RAG) and agents as apps. Every request is authenticated,
limited, traced and costed under its project. Nothing phones home.

This repository has everything you need to try it: a quickstart, small examples you can run in a
few minutes, and the docs. The platform itself is closed source; the examples here are Apache-2.0,
so copy them freely.

<!-- TODO before launch: 30-second GIF of the Portal (Overview → a project's Activity → a trace) -->
<!-- ![Genai4E in 30 seconds](docs/img/tour.gif) -->

[Website](https://genai4e.com) · [Start a free trial](https://genai4e.com/trial) · [Book a pilot](https://genai4e.com/#demo) · [Docs](docs/README.md)

## Try it in 3 commands

1. **Start a free trial.** Sign in with GitHub at **[genai4e.com/trial](https://genai4e.com/trial)** and
   click **Send my license file**. We email you a license file (`license.lic`) straight away: the whole
   product for 30 days, for up to 5 people.
2. **Start Genai4E on your laptop** (Docker, about 4 GB of free memory):

   ```bash
   git clone https://github.com/genai4e-dev/genai4e
   cd genai4e/quickstart/laptop
   cp ~/Downloads/license.lic .          # the file from step 1
   docker compose up -d                  # then open http://localhost:8080
   ```

3. **Sign in** as `admin@example.com` / `demo-password-2026`. The laptop trial comes filled with
   a sample company, Acme, and an offline demo AI model, so you don't need an OpenAI or Anthropic
   key to start.

Want the full install with apps? Install with Helm: guides for [Windows](quickstart/kubernetes/windows.md), [macOS](quickstart/kubernetes/macos.md), [Linux](quickstart/kubernetes/linux.md) and [the cloud](quickstart/kubernetes/cloud.md).

## Examples

Each example is one folder with a README, the code, and the commands to run it.

| # | Example | What you'll see | Runs on |
|---|---|---|---|
| 1 | [Chatbot](examples/01-chatbot/) | A streaming chatbot in 40 lines of Python using the standard OpenAI SDK. Every message shows up in Activity with its cost. | laptop, Kubernetes |
| 2 | [MCP server](examples/02-mcp-server/) | Build a tool server, add it to the company catalog, approve its tools, and call it from Claude Code or any MCP client through Genai4E. | laptop, Kubernetes |
| 3 | [RAG over your documents](examples/03-rag/) | Search your own PDFs as a shared `search` tool, with a private vector database per project. | Kubernetes |
| 4 | [Governance in 10 minutes](examples/04-governance/) | Budgets with a hard stop, back-up models, the tamper-evident audit log, and a compliance report. | laptop, Kubernetes |

## What Genai4E gives you

- **One AI endpoint per project.** OpenAI-compatible, so existing code and SDKs work unchanged.
  Connect OpenAI, Anthropic, Gemini, Azure OpenAI, or your own models (Ollama, vLLM).
- **Cost control.** Spend by project, team, model and person. Monthly budgets, alerts and hard stops.
- **Smart models.** Back-up models that take over during an outage, and traffic split between models.
- **A tool catalog for MCP.** Register MCP servers once, decide which tools each project may use,
  and every tool call is checked and recorded.
- **Apps on your cluster.** Teams push code to Git, and Genai4E builds and runs their MCP servers,
  RAG search and agents, each in its own space.
- **Evidence for auditors.** A tamper-evident audit log, an AI inventory, access reviews and a
  per-project compliance report.
- **Yours to run.** Single sign-on, Helm chart, air-gapped installs, signed images, no telemetry.

## Repository layout

```
quickstart/
  laptop/        Docker Compose: the whole product on one machine, with sample data
  kubernetes/    Helm: a real install on your cluster
examples/        one folder per example, each with its own README
docs/            concepts, architecture, API reference
```

## Get help

- Something in this repository doesn't work: [open an issue](https://github.com/genai4e-dev/genai4e/issues/new/choose).
- Questions about a pilot, pricing or more people: [book a call](https://genai4e.com/#demo).
- Security reports: see [SECURITY.md](SECURITY.md). Please don't open public issues for those.

## License

The examples and docs in this repository are licensed under [Apache-2.0](LICENSE). Genai4E itself
is commercial software: its container images and Helm chart are public, and using them needs a
license file ([30-day free trial](https://genai4e.com/trial); see [docs/licensing.md](docs/licensing.md)).
