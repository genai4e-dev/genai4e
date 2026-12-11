# Example 1: a chatbot

A streaming chatbot in about 40 lines of Python. It uses the standard OpenAI SDK: Genai4E gives
every project an OpenAI-compatible endpoint, so the only change from an ordinary OpenAI app is the
address.

What you'll see in Genai4E afterwards:
- every message in the project's **Activity**, with its tokens, time and cost;
- the spend in **Usage & Cost**, by project, model and person;
- what happens when you hit a limit (try it in [example 4](../04-governance/)).

## Before you start

- Genai4E running: the [laptop trial](../../quickstart/laptop/) or a [Kubernetes install](../../quickstart/kubernetes/).
- Python 3.10 or later.

## 1. Get a key

1. Sign in to the Portal (laptop trial: http://localhost:8080, `admin@example.com` /
   `demo-password-2026`).
2. Open **Profile menu (bottom left) → API keys & Git → Create key**, choose **Support bot**, and copy the key: it's shown only once.
   On your own install, use any project you're an owner or developer of, and a model it may use.

## 2. Run it

```bash
cd examples/01-chatbot
python -m venv .venv
. .venv/bin/activate                                # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
export GENAI4E_KEY=gk_...                           # Windows PowerShell: $env:GENAI4E_KEY="gk_..."
python chat.py
```

On the laptop trial the defaults already point at `http://localhost:8080`, the *Support bot*
project and the offline `demo-fast` model. For your own install, also set `GENAI4E_URL`,
`GENAI4E_PROJECT` and `GENAI4E_MODEL` (see `.env.example`).

Try `GENAI4E_MODEL=always-on`: it's a *smart model* that sends each request to *Demo Flaky*
first, which always fails, so *Demo Smart* answers instead. The request's details in Activity
show both attempts.

## 3. Look at it in the Portal

Open **Projects → Support bot → Activity**. Your messages are at the top. Click one to see each
step with its time, tokens and cost, and who asked.

## Prefer curl?

```bash
curl http://localhost:8080/v1/projects/support-bot/chat/completions \
  -H "Authorization: Bearer $GENAI4E_KEY" -H "Content-Type: application/json" \
  -d '{"model":"demo-fast","messages":[{"role":"user","content":"Hello from curl"}]}'
```

On Windows PowerShell, as one line:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8080/v1/projects/support-bot/chat/completions -Headers @{ Authorization = "Bearer $env:GENAI4E_KEY" } -ContentType "application/json" -Body '{"model":"demo-fast","messages":[{"role":"user","content":"Hello from PowerShell"}]}'
```

## Use it from your own tools

Anything that talks to OpenAI can talk to Genai4E. Set the base URL to
`<GENAI4E_URL>/v1/projects/<project>` and the API key to your Genai4E key:

| Tool | Setting |
|---|---|
| OpenAI SDK (Python, Node) | `base_url` / `baseURL` |
| LangChain | `ChatOpenAI(base_url=..., api_key=...)` |
| LlamaIndex | `OpenAILike(api_base=..., api_key=...)` |
| Environment variables | `OPENAI_BASE_URL` and `OPENAI_API_KEY` |

The model names are the ones your admin switched on, such as `gpt-4o-mini` or `claude-sonnet`;
the project page lists them. Embeddings work the same way, at `/embeddings`.

## Troubleshooting

| Error | What it means |
|---|---|
| `401` | The key is wrong, expired or revoked. Make a new one under **Profile menu → API keys & Git**. |
| `403` `model_not_allowed` | The project may not use that model. The project page lists the ones it may use. |
| `429` | You've hit one of the project's limits: requests or tokens per minute, the daily token allowance, or (code `budget_exceeded`) the monthly budget with its hard stop on. The message says which, and the `Retry-After` header says when it resets. |
| `SSL: CERTIFICATE_VERIFY_FAILED` (Kubernetes) | Your install uses its own certificate. Download its CA as the install notes show, then `export SSL_CERT_FILE=genai4e-ca.crt`. |
