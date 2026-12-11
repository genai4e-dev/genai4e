# Example 2: an MCP server in the company catalog

Build a small MCP server, add it to Genai4E's tool catalog (**Tools**), decide which of its tools a project
may use, and call it from Claude Code or your own code. Genai4E sits in front of the server: it
checks who is calling, hides tools the project may not use, records every call, and keeps the
server's own credentials away from callers.

The server, `office-helper`, has three tools:

| Tool | Changes data? | In a project, once an admin approves it |
|---|---|---|
| `find_office` | no (`readOnlyHint: true`) | starts switched on |
| `list_holidays` | no (`readOnlyHint: true`) | starts switched on |
| `open_facilities_request` | yes | starts switched off until the project turns it on |

## Before you start

- Genai4E running: the [laptop trial](../../quickstart/laptop/) or a [Kubernetes install](../../quickstart/kubernetes/).
- Python 3.10 or later.

```bash
cd examples/02-mcp-server
python -m venv .venv
. .venv/bin/activate                                # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt pytest
pytest -q                                           # 4 passed
```

There are two ways to run the server: on your own machine (path A, works everywhere), or let
Genai4E build and run it from Git (path B, Kubernetes installs with apps switched on).

## Path A: run it yourself, register it in the catalog

**1. Start the server** on your machine:

```bash
python server.py          # http://localhost:8765/mcp
```

**2. Register it** (as an admin): open **Tools → Register a server**.

| Field | Value |
|---|---|
| Name | Office helper |
| Server URL | laptop trial: `http://host.docker.internal:8765/mcp`; your own install: an address the platform can reach |
| Transport | Streamable HTTP |
| Available to projects | on |

Genai4E connects to the server and lists its tools. Under **Developer details**, note the
server's **Address in projects** (for example `office-helper`).

**3. Approve its tools.** On the server's page, review the three tools and click **Save review**.
Approving a tool only makes it available: each project still chooses what it uses. If the server
later changes a tool's description or inputs, that tool goes back to **Needs review**.

**4. Add it to a project.** Open **Projects → Support bot → Tools → Add a tool server**, pick
*Office helper*, then **Save tools**. The two read-only tools are on; switch on
`open_facilities_request` if you want the project to use it.

**5. Try it in the Portal.** On the same tab, **Playground** lets you call a tool as yourself, with
no key.

**6. Call it from code.** Make a key: **Profile menu (bottom left) → API keys & Git → Create key**, choose **Support bot**, and copy the key: it's shown only once. Then:

```bash
export GENAI4E_KEY=gk_...                  # Windows PowerShell: $env:GENAI4E_KEY="gk_..."
export GENAI4E_SERVER=office-helper        # the Address in projects from step 2; PowerShell: $env:GENAI4E_SERVER="office-helper"
python client.py
```

`client.py` connects to `http://localhost:8080/mcp/support-bot/office-helper`, lists the tools
this project may use, and calls `find_office`. Switch a tool off in the project and run it again:
it disappears from the list.

**7. Connect Claude Code** (or any MCP client). The project's Tools tab has **Connect a coding
agent or app** with the exact command. It looks like this:

```bash
claude mcp add --transport http office-helper \
  http://localhost:8080/mcp/support-bot/office-helper \
  --header "Authorization: Bearer $GENAI4E_KEY"
```

On Windows PowerShell, as one line:

```powershell
claude mcp add --transport http office-helper http://localhost:8080/mcp/support-bot/office-helper --header "Authorization: Bearer $env:GENAI4E_KEY"
```

Then ask Claude Code *"What are the office hours in London?"*.

**8. See the record.** The project's **Tools** tab lists recent tool calls: who called which tool,
when, how long it took, and whether it worked. Arguments and results are never stored there.

## Path B: let Genai4E build and run it

On Kubernetes installs with apps switched on, a project can *be* an MCP server: you push code to
its Git repository, and Genai4E tests it, builds it, runs it in the project's own space, and puts
it behind the same checks.

1. **Projects → New project**, *Kind of project*: **MCP server**. Genai4E creates the project's
   Git repository with a starter server.
2. **Get Git access:** on the project page, **Git access → Create a Git token**, and copy the
   **Clone command**.
3. Copy this folder's `server.py`, `requirements.txt`, `tests/` and `genai4e.yaml` over the
   starter's files. Keep the starter's build files (the `ci/` folder and the CI workflow): they
   run your tests and build the server. The server must start with `python server.py`.
4. Push to `main`. The project's **Deployments** show the build and the rollout; a failed rollout
   is rolled back automatically.
5. The server is now on the project's **Tools** tab, with its **Endpoint URL**. Call it with
   `client.py` or Claude Code as in path A, steps 6 and 7.
6. Want other teams to use it? The project's owner can ask to **publish it to the catalog**. Once
   an admin approves, any project can add it, and you see calls by calling project.

`genai4e.yaml` is the only Genai4E-specific file: it says which port and path the server listens
on and how big it is. Genai4E decides everything else.

## Troubleshooting

| Problem | Fix |
|---|---|
| Registering says the server is **Not reachable** | Laptop trial: use `host.docker.internal`, not `localhost`, and check `python server.py` is still running. |
| "That address points inside Genai4E itself" | Genai4E refuses addresses of its own services and loopback addresses. Use `host.docker.internal` or a real hostname. |
| `client.py` lists no tools | The tools aren't approved yet (step 3), or not switched on in this project (step 4). |
| A tool call comes back as an error saying the tool isn't allowed | Genai4E answers refusals as MCP errors, not as HTTP 401/403, so clients don't start a sign-in. Switch the tool on in the project. |
| `401` | The key is wrong, expired, or doesn't belong to someone in this project. |
