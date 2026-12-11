# Install in the cloud or on company servers (EKS, AKS, GKE, any Kubernetes)

A real Genai4E install for your company: a hostname people use, a trusted certificate, and
company sign-in. Commands are for bash; on Windows, run them in WSL or Cloud Shell.

## What you need

- Kubernetes 1.30 or later with a default StorageClass, and `kubectl` pointed at it.
- A network plugin that enforces NetworkPolicy (Calico, Cilium, or your cloud's), if you run apps.
- About 3 GB of memory for everything, or about 0.7 GB without sign-in and apps.
- A hostname, such as `ai.example.com`, whose DNS you can change.
- Helm 3.14 or later, and your license file `license.lic` from
  **[genai4e.com/trial](https://genai4e.com/trial)** (or your Genai4E contact).

## 1. A trusted certificate

App projects (MCP servers, RAG, agents) need a certificate the cluster's nodes trust, because they
pull the apps' images from `https://<hostname>`. The easiest is [cert-manager](https://cert-manager.io)
with Let's Encrypt. Install it once per cluster (cert-manager 1.15 or later, with Gateway API support):

```bash
helm install cert-manager oci://quay.io/jetstack/charts/cert-manager -n cert-manager --create-namespace --set crds.enabled=true --set config.gatewayAPI.enabled=true
```

Let's Encrypt needs the hostname to resolve publicly to the edge (step 3) and port 80 to be reachable.

## 2. Install

```bash
helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e --version 0.11.0 \
  -n genai4e --create-namespace \
  --set hostname=ai.example.com \
  --set adminEmail=you@example.com \
  --set tls.mode=cert-manager --set tls.certManager.email=it@example.com \
  --set-file license=./license.lic
```

Other certificate choices, in place of the `tls.` line:

- Your company's CA as a cert-manager ClusterIssuer: `--set tls.mode=cert-manager --set tls.certManager.issuerRef.name=corp-ca`
- Your own certificate files: `--set-file tls.cert=./fullchain.pem --set-file tls.key=./privkey.pem`
- No line at all: the platform makes its own certificate. Browsers need its CA once, and app
  projects won't work; fine for the AI access portal alone.

Starting small? Add `--set sso.enabled=false --set apps.enabled=false` for the AI access portal only
(about 0.7 GB). Both can be turned on later in the Portal (Profile menu → Integrations).

## 3. Point DNS and sign in

1. Find the edge's address and point your hostname at it (an A record for an IP, a CNAME for a
   load balancer name):

   ```bash
   kubectl -n genai4e-edge get service traefik
   ```

2. Wait until it's ready:

   ```bash
   kubectl -n genai4e-system rollout status deployment/control-plane --timeout=10m
   ```

3. Get the first admin's one-time password and sign in at `https://<hostname>`:

   ```bash
   kubectl -n genai4e-system get secret genai4e-bootstrap-admin-password -o go-template="{{.data.value | base64decode}}"
   ```

4. **Back up the encryption key** right away. This prints it as text; keep it in your vault, apart
   from database backups. Without it, stored provider keys can't be read after a restore.

   ```bash
   kubectl -n genai4e-system get secret genai4e-kek -o jsonpath="{.data.value}"
   ```

## What you'll see

- Step 2 prints `STATUS: deployed` and notes with these same next steps.
- `get service traefik` shows an EXTERNAL-IP or a load balancer name. Still `<pending>` after a few
  minutes? Your cluster has no load balancer: use `--set edge.serviceType=NodePort` and your own.
- With cert-manager, `kubectl -n genai4e-edge get certificate genai4e-tls` turns `READY True` a
  minute or two after DNS points at the edge.
- After signing in you're on the Portal's Home page. Continue with [First steps](README.md#first-steps).

## Company sign-in and GitHub

An admin opens **Profile menu → Integrations** to turn on company sign-in (the bundled sign-in
service, or your Okta, Entra ID, Google or any OpenID Connect provider) and to connect a GitHub
organisation through a GitHub App. New app projects can then keep their code there: builds run on
runners Genai4E starts inside your cluster, one per job.
