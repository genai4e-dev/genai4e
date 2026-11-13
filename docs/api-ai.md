# AI endpoint reference

Every project has an OpenAI-compatible endpoint:

```
https://<your-host>/v1/projects/<project>
```

Use any OpenAI SDK or tool with that base URL and a Genai4E key as the API key.

## Endpoints

| Method and path | What it does |
|---|---|
| `GET /models` | The models this project may use |
| `POST /chat/completions` | Chat, streaming (`"stream": true`) or not, with tools and JSON mode where the model supports them |
| `POST /embeddings` | Embeddings for search |
| `POST /traces/{trace_id}/feedback` | Thumbs up or down on an answer: `{"value": "up" \| "down", "comment": "…"}` |

Requests are passed to the provider as they are, with each provider's format translated for you
(for example, Anthropic models answer in the OpenAI format). Requests can be up to 20 MB.

## Headers

| Header | Direction | What it's for |
|---|---|---|
| `Authorization: Bearer gk_…` | request | your key |
| `x-genai4e-user` | request | who your app is serving, to see usage by end user (or the OpenAI `user` field). Projects can store it hashed. |
| `x-genai4e-app` | request | which of your apps sent it, to see usage by app |
| `traceparent` | request | joins Genai4E's trace to your own OpenTelemetry trace |
| `x-genai4e-trace-id` | response | the trace id: use it for feedback, or to find the request in Activity |

## Errors

Errors use OpenAI's shape, so SDKs show the message:

```json
{"error": {"message": "This project reached its monthly budget, ...", "type": "...", "code": "budget_exceeded", "request_id": "..."}}
```

| Status | `code` | Meaning |
|---|---|---|
| 401 | `authentication_failed` | Missing, wrong, expired or revoked key |
| 403 | `permission_denied`, `model_not_allowed` | You can't use this project, or it may not use that model |
| 429 | `rate_limit_exceeded` | Requests or tokens per minute; see `Retry-After` |
| 429 | `daily_token_limit_exceeded` | The project's daily tokens are used up; resets at midnight UTC |
| 429 | `budget_exceeded` | The monthly budget is reached and its hard stop is on |
| 502, 503, 504 | | The provider failed or timed out (after any back-up models were tried) |

Quote the `request_id` when you ask for help: it finds the request in logs, the audit log and its
trace.
