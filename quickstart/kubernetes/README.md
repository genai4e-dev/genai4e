# Install on Kubernetes (Helm)

A real Genai4E install on your cluster, with single sign-on, a Git server and CI for apps (MCP
servers, RAG, agents), and a vector database. Start empty, connect your own AI providers.

## What you need

- Kubernetes 1.30 or later with a default StorageClass. EKS, AKS, GKE, k3s and OpenShift-like
  clusters work; for a single VM, [k3s](https://k3s.io) is the quickest.
- A hostname for the platform, such as `ai.example.com`. No DNS yet? On a test VM, use
  `<ip-with-dashes>.sslip.io` (for example `203-0-113-7.sslip.io`).
- About 3 GB of memory for everything, or about 0.7 GB without SSO and apps.
- A network plugin that enforces NetworkPolicy (Calico, Cilium or your cloud's), if you run apps.
- Helm 3.14 or later.
- A trial license: register at **[genai4e.com/trial](https://genai4e.com/trial)**.

## Install

```bash
helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
  -n genai4e --create-namespace \
  --set hostname=ai.example.com \
  --set adminEmail=you@example.com \
  --set-file license=./license.lic
```

Or from the chart repository:

```bash
helm repo add genai4e https://charts.genai4e.com
helm install genai4e genai4e/genai4e -n genai4e --create-namespace \
  --set hostname=ai.example.com --set adminEmail=you@example.com --set-file license=./license.lic
```

The notes printed after the install show the next three steps:

1. **Point DNS** for your hostname at the `genai4e-edge` Service's address.
2. **Get the first admin's one-time password** and sign in at `https://<hostname>`.
3. **Back up the encryption key** right away. Without it, stored provider keys can't be read after
   a restore.

Starting small? Add `--set sso.enabled=false --set apps.enabled=false` for the AI access portal
only, then `helm upgrade --reuse-values --set apps.enabled=true` when you want apps.

## First steps

1. **AI Providers:** add a key for OpenAI, Anthropic or Gemini, or an OpenAI-compatible server
   (Azure OpenAI, Groq, Ollama, vLLM). The key is checked before it's saved.
2. **Switch on the models** people may use. Prices are filled in from a built-in list.
3. **Projects → New project.** Copy the key it shows you: it's shown only once.
4. Run [example 1, the chatbot](../../examples/01-chatbot/) against your hostname.

## Your license

- Renew with `helm upgrade genai4e <chart> -n genai4e --reuse-values --set-file license=./new.lic`.
  It applies within a minute, with no restart.
- If a license lapses, AI requests and tool calls keep working. Only changes in the Portal stop
  until a new license is installed.

## Common settings

| Value | Default | What it does |
|---|---|---|
| `hostname` | (required) | The address people use: `https://<hostname>` |
| `adminEmail` | (required) | The first admin's email |
| `license` | | Your license file, with `--set-file` |
| `tls.mode` | `internal` | `internal` makes its own certificate; `files` uses yours (`--set-file tls.cert=… --set-file tls.key=…`) or a cert-manager Secret |
| `sso.enabled` | `true` | The bundled Keycloak for single sign-on |
| `apps.enabled` | `true` | Git server, CI runner and vector database for MCP, RAG and agent apps |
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

## Uninstall

`helm uninstall genai4e -n genai4e` removes the workloads but keeps the platform's namespaces,
which hold the encryption key and the databases, so a later install picks them up again. To
delete everything, remove the namespaces `genai4e-system`, `genai4e-edge`, `genai4e-git`,
`genai4e-ci`, `genai4e-data` and any `p-*` app namespaces. That can't be undone.
