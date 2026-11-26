# Laptop Trial (Docker Compose)

Run Genai4E on one machine in about two minutes — **no AI provider key required**.

The trial pre-seeds a sample company (**Acme**) with:
- Three sample projects (*Support bot*, *Finance AI*, *Sales copilot*) and usage history
- An offline OpenAI-compatible demo model (`demo-fast`, `demo-smart`, `demo-flaky`) plus a smart model (`always-on`) that demonstrates automatic outage fallback
- Two sample MCP tool servers already wired into the catalog
- Tamper-evident audit entries, budget alerts, and compliance reports ready to inspect

> [!IMPORTANT]
> **Trial use only:** The laptop compose file uses plain HTTP on `127.0.0.1`, a fixed demo password, and a single Docker secrets volume. For real teams, SSO, Git-deployed apps (MCP servers, RAG, Agents), and self-hosted connectors, use the [Kubernetes Helm install](../kubernetes/).

---

## Requirements by Machine / OS

| Requirement | macOS (Apple Silicon & Intel) | Windows 11 / 10 | Linux |
|---|---|---|---|
| **Container runtime** | Docker Desktop 4.25+ or OrbStack (allocate ≥ 4 GB RAM) | Docker Desktop with **WSL 2 backend** enabled (≥ 4 GB RAM) | Docker Engine 24+ & Compose v2 plugin (`docker compose version`) |
| **Architecture** | `arm64` (M1–M4) and `amd64` images published | `amd64` (x64) and `arm64` | `amd64` and `arm64` |
| **Free disk** | ~3 GB | ~3 GB | ~3 GB |
| **Default port** | `127.0.0.1:8080` | `127.0.0.1:8080` | `127.0.0.1:8080` |
| **License file** | Free 12-month license from [genai4e.com/trial](https://genai4e.com/trial) | Free 12-month license from [genai4e.com/trial](https://genai4e.com/trial) | Free 12-month license from [genai4e.com/trial](https://genai4e.com/trial) |

---

## Step 1: Clone and Place Your License

```bash
git clone https://github.com/genai4e-dev/genai4e.git
cd genai4e/quickstart/laptop
```

Save the license file emailed to you from [genai4e.com/trial](https://genai4e.com/trial) right next to `compose.yaml` as **`license.lic`**.

> [!WARNING]
> **Windows users:** Make sure File Explorer did not save it as `license.lic.txt`, and make sure `license.lic` is a **file**, not an empty directory. If you run `docker compose up` before creating `license.lic`, Docker creates an empty directory named `license.lic` — remove it (`rmdir license.lic`) before copying the real file.

---

## Step 2: Start Genai4E

```bash
docker compose up -d
```

Watch the one-time setup and sample-data seed finish (about 30–60 seconds on first pull):

```bash
docker compose ps
```

Wait until `proxy`, `portal`, `control-plane`, `mlflow`, `postgres`, and `demo-model` are running/healthy and `seed` shows **`Exited (0)`**.

If you want to verify readiness from your terminal:

```bash
# macOS / Linux / Git Bash
curl -fsS http://localhost:8080/api/status

# Windows PowerShell
Invoke-RestMethod http://localhost:8080/api/status
```

---

## Step 3: Sign In and Explore

Open **http://localhost:8080** in your browser.

| Role | Email | Password |
|---|---|---|
| Platform Admin | `admin@example.com` | `demo-password-2026` |
| Project Developer (sample user) | `priya@acme.example` | `demo-password-2026` |
| Read-only Viewer (sample user) | `alex@acme.example` | `demo-password-2026` |

### 5-Minute Walkthrough

1. **Projects → Support bot → Activity:** Inspect past requests, token counts, costs, and traces.
2. **Usage & Cost:** Compare spend by project, model, and user; see *Finance AI* crossing its 80% budget alert.
3. **Profile (bottom-left) → AI Providers:** Try the **smart model** (`always-on`) that fails over from *Demo Flaky* to *Demo Smart*, or connect a real OpenAI / Anthropic / Gemini / Ollama key.
4. **Tools:** Inspect registered MCP servers, review tool approval states, and call a tool in the **Playground**.
5. **Audit & Evidence:** Click **Check the seal** to verify the HMAC-chained audit log, then open **Projects → Finance AI → Compliance report**.
6. **Run the sample scripts:**
   - [Example 1: Streaming chatbot & smart model fallback](../../examples/01-chatbot/)
   - [Example 2: Register & call your own MCP tool server](../../examples/02-mcp-server/)
   - [Example 4: Rate limits, monthly budget hard stop & compliance](../../examples/04-governance/)

---

## Machine-Specific Adjustments

If you move to a different laptop, hit a port conflict, or want to connect local models or MCP servers running on your host machine, adjust `.env` (copy `.env.example` to `.env`):

### 1. Port 8080 Is Already in Use

Create `.env` next to `compose.yaml`:

```dotenv
DEMO_PORT=8090
```

Then recreate the proxy and control plane:

```bash
docker compose up -d
```

Open **http://localhost:8090**. (`GENAI4E_PUBLIC_URL` automatically updates to `http://localhost:8090`.)

### 2. Connecting Local Ollama, vLLM, or a Local MCP Server

Because Genai4E runs inside Docker containers, **`localhost` inside a container points to the container itself**, not your laptop! Use `host.docker.internal`:

| Host OS | Address to enter in Genai4E Portal | Extra host setting needed? |
|---|---|---|
| **macOS** (Docker Desktop / OrbStack) | `http://host.docker.internal:11434/v1` (Ollama) or `http://host.docker.internal:8765/mcp` (MCP) | None — works out of the box |
| **Windows** (Docker Desktop + WSL 2) | `http://host.docker.internal:11434/v1` or `http://host.docker.internal:8765/mcp` | Make sure your local server binds to `0.0.0.0` (for Ollama: set `OLLAMA_HOST=0.0.0.0:11434` and allow inbound port in Windows Firewall) |
| **Linux** (Docker Engine) | `http://host.docker.internal:11434/v1` or `http://host.docker.internal:8765/mcp` | `compose.yaml` already adds `host.docker.internal:host-gateway`; allow traffic from `docker0` / compose bridge if `ufw` or `firewalld` is active |

### 3. Corporate Proxy or Private Registry Mirror

In `.env`:

```dotenv
# Pull images from your internal mirror instead of ghcr.io
GENAI4E_REGISTRY=registry.corp.example/genai4e
GENAI4E_VERSION=0.9.2
```

### 4. Windows Git Bash Path Note

When running `docker exec` from Git Bash on Windows, prefix commands with `MSYS_NO_PATHCONV=1` so Git Bash does not rewrite container paths like `/run/secrets`:

```bash
MSYS_NO_PATHCONV=1 docker compose exec control-plane ls /run/secrets
```

---

## Daily Operations

| Task | Command |
|---|---|
| Stop (keep data) | `docker compose stop` |
| Start again | `docker compose start` |
| View control-plane logs | `docker compose logs -f control-plane` |
| Renew license (zero downtime) | `cat new.lic > license.lic` *(PowerShell: `Copy-Item new.lic license.lic`)* — picked up within ~60 s |
| Upgrade to a newer version | Update `GENAI4E_VERSION` in `.env`, then `docker compose pull && docker compose up -d` |
| Complete reset (wipe all data & re-seed) | `docker compose down -v && docker compose up -d` |

---

## Troubleshooting

| Symptom | Cause & Fix |
|---|---|
| `compose.yaml` fails with *"license.lic is a directory"* | You ran `docker compose up` before placing `license.lic`. Run `docker compose down`, delete the empty `license.lic` directory, place the real file, and run `docker compose up -d`. |
| Browser shows **"License required"** | Check `license.lic` isn't empty or corrupted (never edit lines other than `#` comments), or upload it via **Profile → License → Install license**. |
| `seed` container exited with non-zero status | Inspect `docker compose logs seed`. Usually caused by a missing/expired license or low Docker memory (< 3 GB). Increase Docker memory to ≥ 4 GB and run `docker compose down -v && docker compose up -d`. |
| Port 8080 refused on WSL 2 / Windows | Check `netstat -ano | findstr :8080` in PowerShell, or set `DEMO_PORT=8090` in `.env`. |
| Local MCP server says **"Not reachable"** | Use `http://host.docker.internal:<port>/mcp`, not `http://localhost:<port>/mcp`. On Linux, check `ufw status` / firewall rules for the Docker bridge subnet. |
| Want Git-deployed MCP servers, RAG, Agents, or SSO | Those run on Kubernetes. Follow the [Kubernetes Quickstart](../kubernetes/) (works on Docker Desktop Kubernetes on the same laptop!). |
