# Install on Kubernetes (Helm)

A real Genai4E install on your cluster, with single sign-on, a Git server and CI for apps (MCP
servers, RAG, agents), and a vector database. Start empty, connect your own AI providers.

## Pick your guide

| Where | Guide | Shell |
|---|---|---|
| Windows PC with Docker Desktop | [windows.md](windows.md) | PowerShell |
| Mac with Docker Desktop | [macos.md](macos.md) | Terminal |
| One Linux machine or VM (k3s) | [linux.md](linux.md) | bash |
| EKS, AKS, GKE or your company's cluster | [cloud.md](cloud.md) | bash |

Each guide is a few copy-paste commands and ends with what you should see. All of them need a
license: start a free 30-day trial at **[genai4e.com/trial](https://genai4e.com/trial)**.

Only want a quick look with sample data and no Kubernetes? Use the [laptop trial](../laptop/).

## Certificates

The default (`tls.mode=internal`) makes the platform's own certificate. Browsers trust it after you
import its CA once (or click past the warning), and everything works, **except app projects on a
real hostname**: the cluster's nodes pull the apps' images from `https://<hostname>` and don't
trust that CA.

- On Docker Desktop or one machine with `hostname=localhost`, Git and its image registry run on
  `http://localhost:30500`, which needs no certificate: apps work out of the box.
- On a real hostname, use cert-manager with Let's Encrypt or your company's CA, or your own
  certificate files: see [cloud.md](cloud.md#1-a-trusted-certificate).

## First steps

1. **Profile menu (bottom left) → AI Providers:** add a key for OpenAI, Anthropic or Gemini, or an
   OpenAI-compatible server (Azure OpenAI, Groq, Ollama, vLLM). The key is checked before it's saved.
2. **Switch on the models** people may use. Prices are filled in from a built-in list.
3. **New project** (left nav): name it and pick its models.
4. **Your key:** **Profile menu (bottom left) → API keys & Git → Create key**, choose the project, and copy the key: it's shown only once.
   Keys belong to people, not projects: what a key may do follows your role in each project.
5. Run [example 1, the chatbot](../../examples/01-chatbot/) against your hostname.

## Your license

- Renew with `helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e -n genai4e --reuse-values --set-file license=./new.lic`,
  or install it under **Profile menu → License**. It applies within a minute, with no restart.
- Without a usable license (after the 14-day grace period), Genai4E can't be used: the Portal, AI
  requests and tool calls are refused until a new one is installed. See [licensing](../../docs/licensing.md).

## Common settings

| Value | Default | What it does |
|---|---|---|
| `hostname` | (required) | The address people use: `https://<hostname>` |
| `adminEmail` | (required) | The first admin's email |
| `license` | | Your license file, with `--set-file` |
| `tls.mode` | `internal` | `internal` makes its own certificate; `files` uses yours (`--set-file tls.cert=… --set-file tls.key=…`) or a cert-manager Secret |
| `sso.enabled` | `true` | Company sign-in with the bundled Keycloak, on at first start. Afterwards it's managed in the Portal (Integrations), which starts and stops Keycloak |
| `apps.enabled` | `true` | Git server, CI runner and vector database for MCP, RAG and agent apps, on at first start. Afterwards turned on and off in the Portal (Integrations) |
| `edge.serviceType` | `LoadBalancer` | Or `NodePort` |
| `images.registry` | `ghcr.io/genai4e-dev` | Point at your mirror for air-gapped installs |

The full list is in the chart's README: `helm show readme oci://ghcr.io/genai4e-dev/charts/genai4e`.

## Verify what you install

Every image and the chart are signed by Genai4E's release workflow:

```bash
cosign verify ghcr.io/genai4e-dev/control-plane:<version> \
  --certificate-identity-regexp '^https://github.com/genai4e-dev/genai4e-platform/' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

Windows PowerShell, as one line:

```powershell
cosign verify ghcr.io/genai4e-dev/control-plane:<version> --certificate-identity-regexp '^https://github.com/genai4e-dev/genai4e-platform/' --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

## Upgrade

```bash
helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e --version 0.11.0 -n genai4e --reuse-values
```

The upgrade reruns the setup Jobs, which only create what's missing and never replace a secret.
Sign-in and the Git server stay as an admin set them in the Portal. Database changes apply when the
platform starts.

## Uninstall

`helm uninstall genai4e -n genai4e` removes the workloads but keeps the platform's namespaces,
which hold the encryption key and the databases, so a later install picks them up again. To
delete everything, remove the namespaces `genai4e-system`, `genai4e-edge`, `genai4e-git`,
`genai4e-ci`, `genai4e-data`, `genai4e-apps-mcp`, `genai4e-apps-rag` and `genai4e-apps-agent`.
That can't be undone.
