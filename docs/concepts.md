# Concepts

The handful of ideas everything in Genai4E is built on.

## Workspace

One Genai4E install is one **workspace**: your company. Workspace roles decide what someone can do
across it:

| Role | Can |
|---|---|
| **Admin** | connect AI providers, switch models on, manage people, register MCP servers, see the audit log |
| **Developer** | create projects (if the workspace allows it) and work in the projects they belong to |
| **Viewer** | look at the projects they belong to: numbers only, never prompts or answers |

With single sign-on, groups in your identity provider set these roles.

## Projects

Everything happens in a **project**: one team's use of AI, with its own models, limits, budget,
people and records. A project has a **kind**:

| Kind | What it is | Needs |
|---|---|---|
| **AI access** | An OpenAI-compatible endpoint for the team's own apps and tools | any install |
| **MCP server** | The team's tool server, built from Git and run by Genai4E | Kubernetes, apps on |
| **Knowledge search (RAG)** | The team's documents in a private vector database, shared as a `search` tool | Kubernetes, apps on |
| **Agent** | The team's agent, built in the Portal without code or from the team's own Git repository; run by Genai4E and shared as an `ask` tool, with per-run limits | Kubernetes, apps on |

Project roles: **owner** (settings, people, budget), **developer** (calls models and tools, pushes
code), **viewer** (sees numbers only).

An app project's code lives in Genai4E's own Git server, or in your GitHub organisation when an
admin has connected one (**Profile menu → Integrations**). On GitHub, every push or merge to `main`
builds in GitHub Actions, on a runner Genai4E starts inside your cluster for that one job, and the
app is deployed in your cluster as usual. People link their GitHub account under **Profile menu →
API keys & Git** to be added to the project's GitHub teams.

## Keys belong to people

A key (`gk_…`) belongs to a person, not to a project. What it can do is worked out on every
request from that person's **current** roles: remove someone from a project and their key stops
working there at once. A key can be narrowed to one project and given an expiry date. Only its
owner sees it or can revoke it, admins included. Make and manage yours under **Profile menu → API
keys & Git**.

Apps that Genai4E runs get their own service identity and key, so nobody's personal key ends up
inside an app.

## Models and smart models

Admins connect **AI providers** (OpenAI, Anthropic, Gemini, Azure OpenAI, or any OpenAI-compatible
server such as Ollama or vLLM) and switch on the **models** people may use, each with a price.
Projects pick from those.

A **smart model** is a name that routes to real models:
- **Back-up models:** try A, and if A's provider is down, B. Only on outages, never on a refusal.
- **Split traffic:** send 70% to one model and 30% to another, for example to compare them.

## The tool catalog

The tool catalog (**Tools** in the Portal) lists MCP servers the company trusts. Admins register a server and approve its
tools. Each project then picks the servers and tools it uses. If a server changes a tool, that
tool needs approving again. Calls go through Genai4E, which checks, records and limits them, and
adds the server's own credential so callers never see it.

## Activity, usage and evidence

- **Activity:** every request, with a step-by-step view of time, tokens and cost. Prompt and answer
  text is kept only if the project's capture setting says so, and only people who can use the
  project see it.
- **Usage & Cost:** spend by project, model, team and person, from Genai4E's own records.
- **Audit & Evidence:** a sealed log of every change, plus compliance reports, the AI inventory and
  access reviews.
