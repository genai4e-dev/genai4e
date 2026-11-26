# Migration, Machine Changes & Operations

Everything you need when changing laptops, moving between operating systems, migrating from the Laptop Trial to Kubernetes, shifting clusters, trusting internal certificates, or running in an air-gapped network.

---

## Trusting the Internal CA on Every OS

If you installed Kubernetes with the default `tls.mode=internal` (for example on Docker Desktop Kubernetes or an internal k3s VM), Genai4E generates its own private Certificate Authority. Export it once:

```bash
# macOS / Linux / Git Bash
kubectl -n genai4e-edge get secret genai4e-internal-ca \
  -o jsonpath='{.data.ca\.crt}' | base64 -d > genai4e-ca.crt

# Windows PowerShell
$ca = kubectl -n genai4e-edge get secret genai4e-internal-ca -o jsonpath='{.data.ca\.crt}'
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($ca)) | Set-Content -Encoding ascii genai4e-ca.crt
```

### 1. System / Browser Trust

| OS | Command |
|---|---|
| **macOS** | `sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain genai4e-ca.crt` |
| **Windows (Admin PowerShell)** | `Import-Certificate -FilePath .\genai4e-ca.crt -CertStoreLocation Cert:\LocalMachine\Root` |
| **Ubuntu / Debian** | `sudo cp genai4e-ca.crt /usr/local/share/ca-certificates/genai4e.crt && sudo update-ca-certificates` |
| **RHEL / Fedora / Rocky** | `sudo cp genai4e-ca.crt /etc/pki/ca-trust/source/anchors/genai4e.crt && sudo update-ca-trust extract` |

### 2. Developer Tools (Python, Node, Git, Coding Agents)

Some CLIs bundle their own CA store instead of reading the OS store:

| Tool | macOS / Linux | Windows PowerShell |
|---|---|---|
| **Python / `httpx` / `openai` / `fastmcp`** | `export SSL_CERT_FILE=/path/to/genai4e-ca.crt` | `$env:SSL_CERT_FILE="C:\path\to\genai4e-ca.crt"` |
| **Node / Claude Code / Cursor / VS Code** | `export NODE_EXTRA_CA_CERTS=/path/to/genai4e-ca.crt` | `$env:NODE_EXTRA_CA_CERTS="C:\path\to\genai4e-ca.crt"` |
| **Git (`git clone` / `git push`)** | `git config --global http.sslCAInfo /path/to/genai4e-ca.crt` | `git config --global http.sslCAInfo C:/path/to/genai4e-ca.crt` |
| **`curl`** | `curl --cacert genai4e-ca.crt https://localhost/api/status` | `curl.exe --cacert genai4e-ca.crt https://localhost/api/status` |

---

## Changing Machines or Moving Environments

### Scenario A: Switching Laptops (Same Docker Compose Trial)

Because the Laptop Trial is meant for local evaluation, the cleanest path on a new machine is a fresh start:

1. Copy your `license.lic` (and `.env`, if customized) to the new machine under `genai4e/quickstart/laptop/`.
2. Run `docker compose up -d`.
3. Note any machine differences:
   - **Port 8080 busy on the new machine?** Set `DEMO_PORT=8090` in `.env`.
   - **Moving macOS ↔ Windows ↔ Linux?** All images are multi-arch (`amd64` + `arm64`). On Windows, ensure Docker Desktop uses the **WSL 2** backend and allocate ≥ 4 GB RAM.

### Scenario B: Upgrading from Laptop Trial to Kubernetes

The Laptop Trial uses a demo seed ("Acme") and plain HTTP; production installs start fresh on Kubernetes so real users, SSO groups, and clean audit chains aren't mixed with demo records:

1. Stop the laptop Compose stack if installing on the **same machine** (frees ports 80/443/8080):
   ```bash
   cd quickstart/laptop && docker compose stop
   ```
2. Install the Helm chart using [quickstart/kubernetes/](../quickstart/kubernetes/) with your `license.lic`.
3. Immediately back up `genai4e-kek` (see [KEK Backup & Restore](#backup-and-disaster-recovery)).
4. Recreate your real AI provider keys, projects, and approved tool connectors in the new cluster (or automate project creation via the [Platform MCP server](coding-agents.md)).

### Scenario C: Moving a Production Kubernetes Install to a New Cluster / Machine

Follow this exact order to preserve every project, user, encrypted secret, usage record, and tamper-evident audit chain:

1. **Quiesce traffic** (scale `control-plane` to 0 in `genai4e-system` during the final dump so no new audit rows land mid-backup):
   ```bash
   kubectl -n genai4e-system scale deploy/control-plane --replicas=0
   ```
2. **Back up the 4 stateful assets:**
   - **Master KEK:** `kubectl -n genai4e-system get secret genai4e-kek -o yaml > genai4e-kek.yaml`
   - **Postgres database (`genai4e` and `mlflow` databases):**
     ```bash
     kubectl -n genai4e-data exec statefulset/postgres -- \
       pg_dumpall -U postgres > genai4e-pg-backup.sql
     ```
   - **Git repositories (if `apps.enabled=true`):** snapshot the `genai4e-git` PVC (or mirror repos via Git).
   - **Vector databases (if using RAG/Agents):** dump from the `pgvector` StatefulSet in `genai4e-data`.
3. **Install Genai4E on the target cluster** with the same version (`--version ...`), your new `hostname` / `storageClass` / `edge.annotations`, and your `license.lic`.
   - *Note:* If your license is bound to a specific `clusterId`, request a re-issued license for the new cluster's `kube-system` UID (`kubectl get ns kube-system -o jsonpath='{.metadata.uid}'`).
4. **Restore KEK before starting control plane:**
   - Scale `control-plane` to 0 on the new cluster.
   - Replace `genai4e-kek` in `genai4e-system` with your backed-up KEK secret.
   - Restore `genai4e-pg-backup.sql` into the new cluster's Postgres.
   - Scale `control-plane` back to 1.
5. **Verify integrity:**
   - Open **Audit & Evidence → Check the seal** — confirms the entire audit chain verifies cleanly with the restored KEK!
   - Update OAuth callback URLs at any connected SaaS provider if your `hostname` changed (`https://<new-hostname>/api/oauth/callback`).

### Scenario D: Changing Hostname or TLS Mode on an Existing Cluster

```bash
helm upgrade genai4e oci://ghcr.io/genai4e-dev/charts/genai4e \
  --version 0.9.2 \
  -n genai4e --reuse-values \
  --set hostname=ai-new.company.com \
  --set tls.mode=cert-manager \
  --set tls.certManager.email=ops@company.com
```

Then update:
1. Your DNS `A`/`CNAME` record to point to `kubectl -n genai4e-edge get svc genai4e-edge`.
2. Any external OIDC / SSO redirect URIs (`https://<new-host>/api/auth/oidc/callback`).
3. Any Workspace Tool Connector OAuth callback URIs (`https://<new-host>/api/oauth/callback`).
4. Client base URLs (`GENAI4E_URL`) and coding-agent MCP configs (`/mcp/_platform`).

---

## Backup and Disaster Recovery

### What to Back Up Regularly

| Asset | Location | Separation rule |
|---|---|---|
| **Master KEK (`genai4e-kek`)** | Secret in `genai4e-system` | **Store in a separate vault** from DB backups. Back up once at install and after any KEK rotation. |
| **Postgres (`genai4e` + `mlflow`)** | StatefulSet in `genai4e-data` | Daily `pg_dump` or volume snapshots. Contains projects, usage, audit chain, and encrypted credentials. |
| **Git & Vectors PVCs** *(if `apps.enabled=true`)* | `genai4e-git` & `genai4e-data` | Daily volume snapshots if teams run MCP/RAG/Agent apps. |
| **Helm values (`values.yaml`)** | Your ops Git repo | Keep values in version control; keep `license.lic` and TLS private keys in your secrets manager. |

> [!WARNING]
> **After a KEK rotation:** Always retain previous KEK files alongside the active KEK (or follow the rotation procedure) so historical audit rows sealed under earlier KEK IDs remain verifiable.

---

## Air-Gapped and Private Registry Installs

Genai4E makes zero phone-home calls and checks licenses strictly offline, making it straightforward to deploy in disconnected networks.

### 1. Images to Mirror (for Release `0.9.2`)

Pull, verify with [Cosign](../quickstart/kubernetes/#verify-what-you-install), re-tag, and push to your internal registry (e.g., `registry.corp.internal/genai4e`):

**Genai4E images:**
- `ghcr.io/genai4e-dev/control-plane:0.9.2`
- `ghcr.io/genai4e-dev/portal:0.9.2`
- `ghcr.io/genai4e-dev/mlflow:0.9.2`
- `ghcr.io/genai4e-dev/keycloak:0.9.2` *(if `sso.enabled=true`)*
- `ghcr.io/genai4e-dev/ci-runner:0.9.2` *(if `apps.enabled=true`)*
- `ghcr.io/genai4e-dev/connector-gworkspace:0.9.2` *(if `connectors.gworkspace.enabled=true`)*
- `ghcr.io/genai4e-dev/connector-m365:0.9.2` *(if `connectors.m365.enabled=true`)*
- `ghcr.io/genai4e-dev/connector-slack:0.9.2` *(if `connectors.slack.enabled=true`)*

**Third-party images (versions pinned in chart `values.yaml`):**
- `postgres:16`
- `traefik:v3.7.14`
- `pgvector/pgvector:0.8.7-pg16-bookworm` *(if `apps.enabled=true`)*
- `codeberg.org/forgejo/forgejo:15.0.10-rootless` *(if `apps.enabled=true`)*

**Helm chart archive:**
```bash
helm pull oci://ghcr.io/genai4e-dev/charts/genai4e --version 0.9.2
```

### 2. Install Offline from Your Mirror

Create a registry pull secret in each platform namespace (if your mirror requires authentication), then install from the local `.tgz` chart:

```bash
helm install genai4e ./genai4e-0.9.2.tgz \
  -n genai4e --create-namespace \
  --set hostname=ai.airgap.internal \
  --set adminEmail=admin@corp.internal \
  --set images.registry=registry.corp.internal/genai4e \
  --set images.postgres=registry.corp.internal/thirdparty/postgres:16 \
  --set images.pgvector=registry.corp.internal/thirdparty/pgvector:0.8.7-pg16-bookworm \
  --set images.traefik=registry.corp.internal/thirdparty/traefik:v3.7.14 \
  --set images.forgejo=registry.corp.internal/thirdparty/forgejo:15.0.10-rootless \
  --set-file tls.cert=./corp-fullchain.pem \
  --set-file tls.key=./corp-privkey.pem \
  --set-file license=./license.lic
```

Connect local/internal OpenAI-compatible inference servers (vLLM, Ollama, TGI, LiteLLM) under **Profile → AI Providers → Custom OpenAI-compatible connection**.

---

## Troubleshooting Matrix

| Symptom | Likely Cause | Fix |
|---|---|---|
| `genai4e-edge` Service stuck in `<pending>` | Cluster has no LoadBalancer controller (bare-metal, kind, minikube) | Run `minikube tunnel`, install MetalLB, or pass `--set edge.serviceType=NodePort`. |
| App pods fail with `ImagePullBackOff` on a real hostname with `tls.mode=internal` | Worker node `containerd` does not trust the internal CA for the in-cluster registry | Use `tls.mode=cert-manager` or `tls.mode=files` on multi-node clusters; or set `apps.localRegistry=true` on single-node k3s/Docker Desktop. |
| Browser shows **"License required"** or **"Degraded"** banner | License missing/expired or MLflow trace store restarting | Check **Profile → License** and `kubectl -n genai4e-system get pods` / `logs deploy/control-plane`. |
| `401` on `/v1` or `/mcp` despite valid key | Key expired, revoked, or user removed from project | Check **Profile → Developer** and the project's **Members** tab. Remember `/mcp/_platform` requires a `manage`-scoped key. |
| OAuth callback fails (`redirect_uri_mismatch`) | Provider OAuth app doesn't list exact callback URL | Add exact `https://<your-host>/api/oauth/callback` (no trailing slash) in Google/Entra/Atlassian/Slack/GitHub OAuth settings. |
| Docker Desktop K8s pods crash with `OOMKilled` | Docker Desktop RAM too low for full stack | Increase Docker Desktop memory to **8–12 GB** in Settings → Resources, or disable unused components (`--set sso.enabled=false`). |
| `Audit seal broken` after cluster migration | New cluster generated a different `genai4e-kek` instead of restoring original | Restore the original `genai4e-kek` secret from your vault and restart `control-plane`. |
