# Install on Linux (k3s, one machine)

Genai4E on one Linux machine or VM (Ubuntu 22.04/24.04, Debian 12, RHEL 9 and similar), using
[k3s](https://k3s.io), a small Kubernetes in one command. Use it on your own Linux PC, or on a cloud
VM for a team trial. Commands are for bash.

> Only want a quick look with sample data? The [laptop trial](../laptop/) runs on Docker alone.

## What you need

- 2 CPUs and 4 GB of memory free (8 GB for everything with company sign-in), 30 GB of disk.
- `sudo`, and ports 80 and 443 free.
- Your license file `license.lic` from **[genai4e.com/trial](https://genai4e.com/trial)**.

## Install

1. Install k3s without its own web proxy (Genai4E brings one), and let your user read its config:

   ```bash
   curl -sfL https://get.k3s.io | sh -s - --disable traefik --write-kubeconfig-mode 644
   echo 'export KUBECONFIG=/etc/rancher/k3s/k3s.yaml' >> ~/.bashrc && export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
   kubectl get nodes        # one node, STATUS Ready
   ```

2. Install Helm:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
   ```

3. Install Genai4E, from the folder that holds `license.lic`. Pick the hostname:

   - **Only you, on this machine:** `localhost`. Git and the image registry for apps then run on
     `http://localhost:30500` and need no certificate.
   - **A VM others reach:** a name that points at the machine. No DNS? Use the IP with dashes and
     `sslip.io`, such as `203-0-113-7.sslip.io`. For apps (MCP servers, RAG, agents), add a trusted
     certificate: see [Install in the cloud](cloud.md#1-a-trusted-certificate).

   ```bash
   helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e --version 0.11.0 -n genai4e --create-namespace --set hostname=localhost --set adminEmail=you@example.com --set sso.enabled=false --set-file license=./license.lic
   ```

   `sso.enabled=false` saves memory; you can turn company sign-in on later in the Portal.

4. Wait until it's ready (3 to 10 minutes the first time, while the images download):

   ```bash
   kubectl -n genai4e-system rollout status deployment/control-plane --timeout=10m
   ```

5. Get the first admin's one-time password:

   ```bash
   kubectl -n genai4e-system get secret genai4e-bootstrap-admin-password -o go-template="{{.data.value | base64decode}}"
   ```

6. Open **https://localhost** (or `https://<your hostname>`), get past the certificate warning, and
   sign in as `you@example.com` with that password. You'll be asked to choose a new one.

## What you'll see

- Step 3 prints `STATUS: deployed` and some notes. The notes repeat steps 4 and 5.
- Step 4 ends with `deployment "control-plane" successfully rolled out`.
- After signing in you're on the Portal's Home page, with no AI providers yet. Continue with
  [First steps](README.md#first-steps).

## Stop the browser warning (optional)

The platform makes its own certificate. Save its CA and import it in your browser (Chrome:
Settings → Privacy and security → Security → Manage certificates; Firefox: Settings → Privacy &
Security → Certificates):

```bash
kubectl -n genai4e-edge get configmap genai4e-ca -o jsonpath="{.data.ca\.crt}" > genai4e-ca.crt
```

For a team VM, a trusted certificate is nicer: see [Certificates](README.md#certificates).

## Back up the encryption key

This prints the key as text. Keep it in a password manager, apart from any database backup:

```bash
kubectl -n genai4e-system get secret genai4e-kek -o jsonpath="{.data.value}"
```

## If something's wrong

| You see | Do this |
|---|---|
| `Kubernetes cluster unreachable` | `export KUBECONFIG=/etc/rancher/k3s/k3s.yaml` |
| The site doesn't answer | `kubectl -n genai4e-edge get service traefik` should show the machine's address under EXTERNAL-IP. `<pending>`: something else uses port 80 or 443 (k3s installed without `--disable traefik`?) |
| Others can't reach a VM | Open ports 80 and 443 in its firewall or security group |
| Step 4 times out | `kubectl get pods -A` shows what's still starting; check free memory with `free -h` |

## Start over or remove it

```bash
helm uninstall genai4e -n genai4e
kubectl delete namespace genai4e-system genai4e-edge genai4e-git genai4e-ci genai4e-data genai4e-apps-mcp genai4e-apps-rag genai4e-apps-agent
```

The second command deletes all data and the encryption key. It can't be undone. To remove k3s too:
`/usr/local/bin/k3s-uninstall.sh`.
