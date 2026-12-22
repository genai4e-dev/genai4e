# Architecture

Genai4E runs entirely inside your network. Nothing calls home: the only outbound connections go to
the AI providers you connect and the MCP servers you register.

## What runs where

| Part | What it does |
|---|---|
| **Edge** | HTTPS entry point (Traefik on Kubernetes, Caddy with Docker Compose) |
| **Portal** | The web app people use |
| **Control plane** | The API, the AI endpoint (`/v1`), the tool endpoint (`/mcp`), limits, usage and audit |
| **Postgres** | Projects, people, keys (hashed), prices, usage records, the audit log |
| **Trace store** | Step-by-step detail of each request (MLflow, used only as storage) |
| **Single sign-on** | Your own OpenID Connect provider (any install), or the bundled Keycloak (Kubernetes, started by the Portal while it's in use); set up in the Portal |
| **Git server and CI runner** | Where teams push their MCP servers, knowledge bases and agents (Kubernetes; turned on and off in the Portal, runs only while on). Or your own GitHub organisation, connected in the Portal through a GitHub App: new app projects then keep their code there, builds show in the repository's Actions tab and run on just-in-time runners inside your cluster, images stay in Genai4E's registry, and project roles reach GitHub teams for people who link their GitHub account |
| **Vector database** | Postgres with pgvector, one private database per knowledge or agent project |
| **Agent image** | Runs every agent built in the Portal, one pod per agent, with the instructions its team published |
| **App namespaces** | One Kubernetes namespace per kind of app (MCP, RAG, agent), with its own quota and network rules |

## What happens on an AI request

```
your app ──► /v1/projects/{project}/chat/completions
               1. key → person → their current role in the project
               2. model allowed? limits and budget left?
               3. send to the provider (or the back-up model on an outage)
               4. stream the answer back unchanged
               5. afterwards: usage record (tokens, cost), trace, audit of refusals
```

Steps 1 and 2 need no database query on a warm request, so the overhead is a few milliseconds.
Usage records are written in the background and are never lost or counted twice.

## What happens on a tool call

```
Claude Code / agent ──► /mcp/{project}/{server}
               1. same key and role checks as /v1
               2. is this tool approved, and picked by this project?
               3. relay to the server with the server's own credential
               4. record the call (who, which tool, how long, outcome; never arguments or results)
```

## Apps on Kubernetes

When a team pushes to its project's repository, CI runs the tests and assembles the image without
Docker or privileged builders. Genai4E then deploys it into the project's namespace. Teams never
write Kubernetes files: Genai4E renders every object, with restricted pod security (non-root,
read-only file system, no added capabilities) and network rules that only let the platform in. A
rollout that fails is rolled back.

## Scaling

The control plane is one process per install, and the data path is built so that one process keeps
up with large teams. Postgres is the only stateful dependency: there's no Redis, Kafka or message
queue to run.
