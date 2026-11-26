# Kubernetes Install (Helm)

The production-grade way to run Genai4E — on a **local laptop cluster** (Docker Desktop Kubernetes, k3s, kind) or an **enterprise cloud/on-prem cluster** (AWS EKS, Azure AKS, Google GKE, bare-metal k3s/kubeadm).

One Helm chart deploys the complete platform:
- **Control plane, Portal, Postgres, and MLflow trace store**
- **Edge HTTPS ingress (Traefik)** with Gateway API
- **Bundled Single Sign-On (Keycloak)** or your existing OIDC identity provider
- **App Platform** — built-in Git server (Forgejo), rootless CI runner, isolated per-project namespaces, and private `pgvector` databases for **MCP servers, Knowledge bases (RAG), and Agents**
- **Optional first-party self-hosted connectors** (`connectors.gworkspace`, `connectors.m365`, `connectors.slack`)

---

## Prerequisites & Sizing

### Tools on Your Workstation

| Tool | Minimum version | Install check |
|---|---|---|
| `kubectl` | 1.29+ | `kubectl version --client` |
| `helm` | 3.14+ (OCI support) | `helm version` |
| Kubernetes cluster | 1.29+ | `kubectl get nodes` |
| License file | Free, Pilot, or Paid ([genai4e.com/trial](https://genai4e.com/trial)) | `ls -l license.lic` |

### Cluster Resource Sizing

| Profile | Helm flags | Minimum CPU | Minimum RAM | Persistent Storage |
|---|---|---|---|---|
| **Core only** (AI gateway + MCP proxy, no apps, no SSO) | `--set apps.enabled=false --set sso.enabled=false` | 2 vCPU | 4 GB | 10 GB (`postgres` + `mlflow`) |
| **Full platform — single laptop / pilot** | Defaults (`apps.enabled=true`, `sso.enabled=true`) | 4 vCPU | 8 GB | 30 GB (`postgres`, `mlflow`, `git`, `vectors`) |
| **Production + Self-Hosted Connectors** | Defaults + `connectors.*.enabled=true` + larger volumes | 8+ vCPU | 16+ GB | 100+ GB (fast SSD StorageClass) |

> [!IMPORTANT]
> **NetworkPolicy enforcement:** For strict pod-to-pod isolation across app namespaces, use a CNI that enforces Kubernetes `NetworkPolicy` (Calico, Cilium, AWS VPC CNI with network policies, Azure CNI, or GKE Dataplane V2). Default k3s Flannel and Docker Desktop K8s allow the platform to run cleanly for local dev/testing, while production clusters should enable NetworkPolicy enforcement.

---

## Choose Your Cluster Environment

Pick the section matching where you are installing. Every recipe installs the exact same signed OCI chart (`oci://ghcr.io/genai4e-dev/charts/genai4e`).

### Local Single-Machine Installs

#### Option A: Docker Desktop Kubernetes (macOS & Windows)

Best for trying the **full platform** (including MCP servers, RAG, Agents, Platform MCP, and self-hosted connectors) on your laptop.

1. In **Docker Desktop → Settings**:
   - **Resources:** allocate at least **4 CPUs** and **8 GB RAM** (10–12 GB recommended if running multiple RAG/Agent apps).
   - **Kubernetes:** tick **Enable Kubernetes** and click **Apply & Restart**.
2. Verify context:
   ```bash
   kubectl config use-context docker-desktop
   kubectl get nodes
   ```
3. Install Genai4E (`hostname=localhost` automatically enables `apps.localRegistry=true` on NodePort `30500` so local nodes pull built app images with zero external registry or TLS headaches):

   **macOS / Linux / Git Bash:**
   ```bash
   helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
     --version 0.9.2 \
     -n genai4e --create-namespace \
     --set hostname=localhost \
     --set adminEmail=you@company.com \
     --set-file license=./license.lic
   ```

   **Windows PowerShell:**
   ```powershell
   helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e `
     --version 0.9.2 `
     -n genai4e --create-namespace `
     --set hostname=localhost `
     --set adminEmail=you@company.com `
     --set-file license=.\license.lic
   ```

4. Wait for pods to become ready (first image pull takes 2–4 minutes):
   ```bash
   kubectl get pods -A -l app.kubernetes.io/part-of=genai4e
   ```

> [!TIP]
> **Already running something on port 443 on your laptop?** Stop the laptop Compose stack (`docker compose stop`) or any local nginx/Caddy service before installing, because Traefik binds `LoadBalancer` port `443` on `localhost`.

---

#### Option B: Single Linux VM with k3s

Best for an internal team sandbox or shared pilot on one Ubuntu/Debian/RHEL VM (4 vCPU, 8–16 GB RAM, 60 GB disk).

1. Install **k3s without its bundled Traefik** (Genai4E installs its own Gateway API Traefik):
   ```bash
   curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--disable traefik" sh -
   mkdir -p ~/.kube
   sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
   sudo chown "$(id -u):$(id -g)" ~/.kube/config
   ```
2. Install Genai4E:
   - **With a real DNS name & Let's Encrypt** (port 80 & 443 reachable from internet — install `cert-manager` first, see [TLS Modes](#tls-modes)):
     ```bash
     helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
       --version 0.9.2 \
       -n genai4e --create-namespace \
       --set hostname=ai.yourcompany.com \
       --set adminEmail=you@yourcompany.com \
       --set tls.mode=cert-manager \
       --set tls.certManager.email=ops@yourcompany.com \
       --set-file license=./license.lic
     ```
   - **Private/internal VM without public DNS** (using an internal hostname or `<VM_IP>.sslip.io` + internal CA + local registry):
     ```bash
     helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
       --version 0.9.2 \
       -n genai4e --create-namespace \
       --set hostname=ai.internal.example \
       --set adminEmail=you@yourcompany.com \
       --set apps.localRegistry=true \
       --set-file license=./license.lic
     ```
     > Setting `apps.localRegistry=true` on a single-node k3s VM lets k3s pull built app images from `http://localhost:30500` even when `hostname` is not `localhost`.

---

#### Option C: kind or minikube

On `kind` or `minikube`, cloud `LoadBalancer` services stay `<pending>` unless you run `minikube tunnel` or MetalLB. For quick testing, switch the edge service to `NodePort` or run `minikube tunnel`:

```bash
# Example with minikube (run `minikube tunnel` in a separate terminal)
minikube start --cpus=4 --memory=8192 --disk-size=40g
helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
  --version 0.9.2 \
  -n genai4e --create-namespace \
  --set hostname=localhost \
  --set adminEmail=you@company.com \
  --set-file license=./license.lic
```

---

### Cloud and Enterprise Clusters

For multi-node cloud clusters, create a `values.yaml` file (keep it in your ops Git repo — **never commit `license.lic` or TLS private keys**):

#### AWS EKS (`values-eks.yaml`)

```yaml
hostname: ai.example.com
adminEmail: admin@example.com

tls:
  mode: cert-manager
  certManager:
    email: platform@example.com
    # Or use your internal CA ClusterIssuer:
    # issuerRef: { name: corp-ca, kind: ClusterIssuer }

edge:
  serviceType: LoadBalancer
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-type: external
    service.beta.kubernetes.io/aws-load-balancer-nlb-target-type: ip
    service.beta.kubernetes.io/aws-load-balancer-scheme: internal   # or internet-facing

storageClass: gp3
storage:
  postgres: 50Gi
  mlflow: 50Gi
  git: 50Gi
  vectors: 100Gi
```

#### Azure AKS (`values-aks.yaml`)

```yaml
hostname: ai.example.com
adminEmail: admin@example.com

tls:
  mode: cert-manager
  certManager:
    email: platform@example.com

edge:
  serviceType: LoadBalancer
  annotations:
    service.beta.kubernetes.io/azure-load-balancer-internal: "true"  # omit for public

storageClass: managed-csi-premium
storage:
  postgres: 50Gi
  mlflow: 50Gi
  git: 50Gi
  vectors: 100Gi
```

#### Google GKE (`values-gke.yaml`)

```yaml
hostname: ai.example.com
adminEmail: admin@example.com

tls:
  mode: cert-manager
  certManager:
    email: platform@example.com

edge:
  serviceType: LoadBalancer
  annotations:
    networking.gke.io/load-balancer-type: Internal   # omit for external

storageClass: premium-rwo
storage:
  postgres: 50Gi
  mlflow: 50Gi
  git: 50Gi
  vectors: 100Gi
```

Install with your values file:

```bash
helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
  --version 0.9.2 \
  -n genai4e --create-namespace \
  -f values-eks.yaml \
  --set-file license=./license.lic
```

Point DNS (`A` or `CNAME` record for `hostname`) at the edge LoadBalancer address:

```bash
kubectl -n genai4e-edge get svc genai4e-edge
```

> [!WARNING]
> **Volume sizes are fixed at install time:** Kubernetes `StatefulSet` PVCs cannot be resized solely by changing `storage.*` in Helm values later without manual PVC expansion. Choose generous `storage.*` sizes and the right `storageClass` before first install.

---

## TLS Modes

| Mode | When to use | Helm flags |
|---|---|---|
| **`internal`** *(default)* | Local laptop (`localhost`), internal test clusters | Default. Genai4E generates its own CA. Users & SDKs trust `genai4e-ca.crt` once (steps below). *Note: Multi-node clusters building apps on a real hostname should use `cert-manager` or `files` so containerd on worker nodes trusts the internal registry.* |
| **`cert-manager` (Let's Encrypt)** | Public DNS reachable on port 80 | Install `cert-manager` with `--set config.enableGatewayAPI=true`, then pass `--set tls.mode=cert-manager --set tls.certManager.email=ops@company.com`. |
| **`cert-manager` (Corporate CA)** | Private enterprise PKI / Vault / Venafi | `--set tls.mode=cert-manager --set tls.certManager.issuerRef.name=corp-ca --set tls.certManager.issuerRef.kind=ClusterIssuer` |
| **`files` (BYO Cert)** | Existing wildcard or corporate certificate | `--set-file tls.cert=./fullchain.pem --set-file tls.key=./privkey.pem` (or pre-create TLS Secret `genai4e-tls` in namespace `genai4e-edge`). |

---

## Post-Install Steps (Do These Immediately!)

### 1. Get Your First Admin Password

**macOS / Linux / Git Bash:**
```bash
kubectl -n genai4e-system get secret genai4e-bootstrap-admin-password \
  -o jsonpath='{.data.value}' | base64 -d; echo
```

**Windows PowerShell:**
```powershell
$b64 = kubectl -n genai4e-system get secret genai4e-bootstrap-admin-password -o jsonpath='{.data.value}'
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($b64))
```

Sign in at `https://<hostname>` and change your password right away.

### 2. Back Up the Key-Encryption Key (KEK) — CRITICAL!

Genai4E encrypts all AI provider keys, MCP server secrets, and per-user OAuth tokens with a master KEK stored in `genai4e-system/genai4e-kek`. **Keep a backup separate from your database backups** — without the KEK, encrypted secrets cannot be recovered and the audit chain cannot be verified after a restore.

**macOS / Linux / Git Bash:**
```bash
kubectl -n genai4e-system get secret genai4e-kek -o jsonpath='{.data.kek}' | base64 -d > genai4e-kek.backup
chmod 600 genai4e-kek.backup
```

**Windows PowerShell:**
```powershell
$b64 = kubectl -n genai4e-system get secret genai4e-kek -o jsonpath='{.data.kek}'
[IO.File]::WriteAllBytes("genai4e-kek.backup", [Convert]::FromBase64String($b64))
```

Move `genai4e-kek.backup` into your enterprise secrets vault (1Password, HashiCorp Vault, AWS Secrets Manager, Azure Key Vault) and delete the local copy.

### 3. Trust the Internal CA (Only if `tls.mode=internal`)

Export the CA certificate:

```bash
# macOS / Linux / Git Bash
kubectl -n genai4e-edge get secret genai4e-internal-ca -o jsonpath='{.data.ca\.crt}' | base64 -d > genai4e-ca.crt

# Windows PowerShell
$ca = kubectl -n genai4e-edge get secret genai4e-internal-ca -o jsonpath='{.data.ca\.crt}'
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($ca)) | Set-Content -Encoding ascii genai4e-ca.crt
```

Then trust it for your OS, Python, Node, Git, and coding agents — see **[Trusting the Internal CA on Every OS](../../docs/migration-and-operations.md#trusting-the-internal-ca-on-every-os)**.

---

## Optional: Enable Self-Hosted Enterprise Tool Connectors

Genai4E ships stateless, zero-secret first-party MCP connectors for **Google Workspace**, **Microsoft 365**, and **Slack** that run inside your cluster (namespace `genai4e-apps-mcp`) so employee data never transits third-party middleware:

```bash
helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
  --version 0.9.2 \
  -n genai4e --reuse-values \
  --set connectors.gworkspace.enabled=true \
  --set connectors.m365.enabled=true \
  --set connectors.slack.enabled=true
```

Then open **Tools → Connect a workspace tool** in the Portal and follow [Enterprise Tool Connectors](../../docs/tool-connectors.md) to configure OAuth 2.0 credentials, argument guardrails, and human-in-the-loop approvals.

---

## Common Helm Values Reference

| Value | Default | Purpose |
|---|---|---|
| `hostname` | *(required)* | Public or internal hostname (`https://<hostname>`) |
| `adminEmail` | *(required)* | Initial platform administrator email |
| `license` | *(required)* | Pass via `--set-file license=./license.lic` (or pre-create secret `genai4e-license` in `genai4e-system`) |
| `tls.mode` | `internal` | `internal`, `cert-manager`, or `files` |
| `sso.enabled` | `true` | Deploy bundled Keycloak OIDC at `/auth` |
| `apps.enabled` | `true` | Enable Git server, CI runner, isolated app namespaces & `pgvector` for MCP/RAG/Agents |
| `apps.localRegistry` | `auto` | `auto` (on when `hostname=localhost`), `true` (single-node k3s), or `false` |
| `edge.serviceType` | `LoadBalancer` | `LoadBalancer` or `NodePort` |
| `storageClass` | `""` | Cluster default, or e.g. `gp3`, `managed-csi-premium`, `premium-rwo` |
| `images.registry` | `ghcr.io/genai4e-dev` | Override for private/air-gapped registries |
| `imagePullSecrets` | `[]` | Pull secret names for private registries |
| `connectors.{gworkspace,m365,slack}.enabled` | `false` | Deploy stateless self-hosted MCP connectors inside your cluster |
| `extraConfig` | `{}` | Additional `GENAI4E_*` environment variables (e.g., `GENAI4E_TRACE_RETENTION_DAYS: "90"`) |

---

## Verify What You Install

Every Genai4E container image and Helm chart is signed with **Sigstore Cosign** (keyless OIDC via GitHub Actions). Verify before deploying into regulated environments:

```bash
# Verify the Helm chart
cosign verify ghcr.io/genai4e-dev/charts/genai4e:0.9.2 \
  --certificate-identity-regexp '^https://github\.com/genai4e-dev/genai4e-platform/\.github/workflows/release\.yml@refs/tags/v' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com

# Verify a container image (repeat for portal, mlflow, ci-runner, keycloak, connector-gworkspace)
cosign verify ghcr.io/genai4e-dev/control-plane:0.9.2 \
  --certificate-identity-regexp '^https://github\.com/genai4e-dev/genai4e-platform/\.github/workflows/release\.yml@refs/tags/v' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

---

## Upgrading, Renewing & Uninstalling

### Renew License (Zero Downtime)

```bash
helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
  --version 0.9.2 \
  -n genai4e --reuse-values \
  --set-file license=./new-license.lic
```

Applies within ~60 seconds with no pod restart.

### Upgrade Genai4E Version

1. Back up Postgres and confirm your `genai4e-kek` backup is safe.
2. Run:
   ```bash
   helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
     --version <new-version> \
     -n genai4e --reuse-values
   ```
   Database migrations run automatically on control-plane startup under an advisory lock.

### Uninstall

```bash
# Removes Deployments/Services while KEEPING namespaces & PVCs safe by default
helm uninstall genai4e -n genai4e
```

To permanently delete all data and namespaces (irreversible):

```bash
kubectl delete ns genai4e genai4e-system genai4e-edge genai4e-git genai4e-ci genai4e-data genai4e-apps-mcp --ignore-not-found
```

---

## Next Steps

- **Build your first app:** [Templates & Features Handbook](../../docs/templates.md)
- **Drive Genai4E from Claude Code / Cursor:** [Coding Agents & Platform MCP](../../docs/coding-agents.md)
- **Connect Google Workspace, Jira, Slack & Guardrails:** [Enterprise Tool Connectors](../../docs/tool-connectors.md)
- **Moving machines, CA trust & disaster recovery:** [Migration & Operations](../../docs/migration-and-operations.md)
