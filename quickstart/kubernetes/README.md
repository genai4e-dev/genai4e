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
- For apps (MCP servers, RAG, agents) on a real hostname: a certificate your nodes trust. The
  easiest is [cert-manager](https://cert-manager.io) with Let's Encrypt; see [Certificates](#certificates).
- Helm 3.14 or later.
- A license: start a free 30-day trial at **[genai4e.com/trial](https://genai4e.com/trial)**.

## Install

```bash
helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e --version 0.11.0 \
  -n genai4e --create-namespace \
  --set hostname=ai.example.com \
  --set adminEmail=you@example.com \
  --set-file license=./license.lic
```

On Windows PowerShell or Command Prompt, the `\` line breaks don't work: run it as one line.

```powershell
helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e --version 0.11.0 -n genai4e --create-namespace --set hostname=ai.example.com --set adminEmail=you@example.com --set-file license=./license.lic
```

`--version` pins the release; without it Helm takes the newest one.

The notes printed after the install show the next three steps:

1. **Point DNS** for your hostname at the `genai4e-edge` Service's address.
2. **Get the first admin's one-time password** and sign in at `https://<hostname>`. With the
   default certificate (`tls.mode=internal`), browsers need the platform's CA once: the notes show
   how to download `genai4e-ca.crt`.
3. **Back up the encryption key** right away. Without it, stored provider keys can't be read after
   a restore.

Starting small? Add `--set sso.enabled=false --set apps.enabled=false` for the AI access portal
only (about 0.7 GB). Both can be turned on later without an upgrade: an admin opens **Profile menu →
Integrations** and turns on our Git server (for MCP, RAG and agent apps) or company sign-in, with our
sign-in service or your own provider (Okta, Entra ID, Google, any OpenID Connect). Each part runs
only while it's on.

Using GitHub? The same page connects your GitHub organisation through a GitHub App. New app
projects can then keep their code there: builds show in the repository's Actions tab and run on
runners Genai4E starts inside your cluster, one per job. People link their GitHub account under
**Profile menu → API keys & Git** to join the project's GitHub teams.

## Certificates

The default (`tls.mode=internal`) makes the platform's own certificate. Browsers trust it after you
import its CA once, and everything works, **except app projects on a real hostname**: the
cluster's nodes pull the apps' images from `https://<hostname>` and don't trust that CA. For apps,
let cert-manager get a trusted certificate:

```bash
# once per cluster (cert-manager 1.15 or later, with Gateway API support)
helm install cert-manager oci://quay.io/jetstack/charts/cert-manager -n cert-manager --create-namespace   --set crds.enabled=true --set config.gatewayAPI.enabled=true

# then add to the Genai4E install
  --set tls.mode=cert-manager --set tls.certManager.email=it@example.com      # Let's Encrypt
# or, with your company's CA as a cert-manager ClusterIssuer:
  --set tls.mode=cert-manager --set tls.certManager.issuerRef.name=corp-ca
```

Let's Encrypt needs the hostname to resolve publicly to the edge and port 80 to be reachable. Or
bring your own certificate: `--set-file tls.cert=./fullchain.pem --set-file tls.key=./privkey.pem`.

### Docker Desktop or one machine

With `--set hostname=localhost` (Docker Desktop's Kubernetes), Git and its image registry run on
`http://localhost:30500`, which needs no certificate: apps work out of the box. On a one-machine
k3s with a real hostname, add `--set apps.localRegistry=true` for the same.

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
