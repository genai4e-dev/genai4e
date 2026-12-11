# Laptop trial (Docker Compose)

The whole Genai4E product on one machine, filled with a sample company called **Acme** and an
offline demo AI model. You don't need an OpenAI, Anthropic or Gemini key to start.

> For trying Genai4E only. It runs over plain HTTP on `localhost` with a known password. For a real
> install, use the [Helm chart](../kubernetes/README.md).

## What you need

- Docker Desktop (Windows, macOS) or Docker Engine 24+ with Compose v2 (Linux).
- About 4 GB of free memory and 5 GB of disk.
- A license: sign in at **[genai4e.com/trial](https://genai4e.com/trial)** and click **Send my license
  file**; we email you `license.lic` (a free 30-day trial for up to 5 people).

## Start it

```bash
cd quickstart/laptop
cp ~/Downloads/license.lic .     # your license, next to compose.yaml
docker compose up -d
```

The first start downloads the images and fills in the sample data. That takes 2 to 5 minutes.
Watch it with `docker compose logs -f seed`: it ends with `done. Open http://localhost:8080`.

Then open **http://localhost:8080**. Use `localhost`, not `127.0.0.1`.

| Sign in as | Email | Password | Sees |
|---|---|---|---|
| Platform admin | `admin@example.com` | `demo-password-2026` | everything: AI providers, people, usage, audit, compliance |
| Developer | `priya@example.com` | `demo-password-2026` | only her own projects |

## Take the 10-minute tour

1. **Home:** this month's spend, requests, projects and people.
2. **Usage & Cost:** spend by project, model, team and person. *Finance AI* is close to its
   budget, and its alert has fired.
3. **Projects → Support bot → Activity:** open a request to see each step with its time, tokens
   and cost. Look for one that says *"Answered by Demo Smart after Demo Flaky failed"*: that's a
   back-up model taking over during an outage.
4. **Profile menu (bottom left) → AI Providers:** the demo connection and its prices. A real
   OpenAI, Anthropic or Gemini key is added the same way.
5. **Make your own request:** follow [example 1, the chatbot](../../examples/01-chatbot/).
6. **Compliance** (on *Finance AI*), and **Profile menu → Audit & Evidence → Verify**.
7. **Tools:** shared tool servers. [Example 2](../../examples/02-mcp-server/) adds your own;
   **Playground** lets you try any of them by hand.
8. Sign out and sign in as **Priya** to see what a developer sees.

## Use a real AI model (optional)

As the admin, open **Profile menu → AI Providers** and add a key for OpenAI, Anthropic or Gemini, or any
OpenAI-compatible server. For a model running on this machine, such as Ollama, use the address
`http://host.docker.internal:11434/v1`.

## Stop, reset, remove

| What | Command |
|---|---|
| Pause (keeps the data) | `docker compose stop` |
| Resume | `docker compose start` |
| Start over with fresh sample data | `docker compose down -v`, then `docker compose up -d` |
| Remove everything | `docker compose down -v` |

## Your license

- The trial license is valid for 30 days. The Portal shows a banner in the last 7 days, and
  **Profile menu → License** shows its dates and limits.
- **Renew or extend** by replacing the file's contents (`cat new.lic > license.lic`) or under
  **Profile menu → License**. Genai4E reads it again within a minute, so nothing needs a restart.
- Without a valid license, Genai4E **can't be used**: only signing in and the License page work.
  The sample data can't be filled in either, so start with the license in place.
- Want more people, or a pilot on your own infrastructure? [Book a call](https://genai4e.com/#demo).

## Settings

All optional. Copy `.env.example` to `.env` and change what you need: the version, the port,
where your license file is, and the sign-in details.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `bind source path does not exist: .../license.lic` | Put your license next to `compose.yaml` as `license.lic`, or set `GENAI4E_LICENSE_FILE` in `.env`. |
| "Ask your workspace admin to install a license", or the License page says the license "was not issued by a key this Genai4E release trusts" | Your Genai4E version is older than your license. Pull the version in `compose.yaml` (`docker compose pull`, then `docker compose up -d`); if you set `GENAI4E_VERSION` in `.env`, remove it. Sign in as the admin to see the License page. |
| A red banner says the license is missing or invalid | The file isn't the one we emailed, or it was edited. Copy it again; only the long line at the end matters. |
| `docker compose logs seed` ends with an error about the license | Fix the license (above), then start over: `docker compose down -v`, then `docker compose up -d`. |
| Port 8080 is already in use | Set `DEMO_PORT=8081` in `.env` and open http://localhost:8081. |
| Sign-in says "Cross-origin request rejected" | Open `http://localhost:<port>`, not `127.0.0.1`. |
| Empty dashboards | The sample data is still loading: `docker compose logs -f seed`. |
| Anything else | `docker compose ps` shows each service's health; `docker compose logs <service>` shows why. Still stuck? [Open an issue](https://github.com/genai4e-dev/genai4e/issues/new/choose). |
