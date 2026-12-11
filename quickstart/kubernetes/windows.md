# Install on Windows (Docker Desktop)

Genai4E on your Windows PC, using the Kubernetes that comes with Docker Desktop. Good for trying the
whole product, apps included. Every command below is one line for **PowerShell**.

> Only want a quick look with sample data? The [laptop trial](../laptop/) needs no Kubernetes.

## What you need

- Docker Desktop with **Kubernetes turned on**: Settings → Kubernetes → Enable Kubernetes → Apply.
  Wait until the whale menu shows *Kubernetes running*.
- About 4 GB of memory free for Docker Desktop (Settings → Resources, if your version shows it).
- Nothing else listening on ports 80 and 443 (IIS, another web server, the laptop trial is fine: it uses 8080).
- Helm: `winget install Helm.Helm`, then open a new PowerShell window.
- Your license file `license.lic` from **[genai4e.com/trial](https://genai4e.com/trial)**.

## Install

Open PowerShell in the folder that holds `license.lic`.

1. Check that you're talking to Docker Desktop's cluster (it should say `docker-desktop`):

   ```powershell
   kubectl config current-context
   ```

2. Install. Keep `hostname=localhost`: Git and the image registry for apps then run on
   `http://localhost:30500` and need no certificate. `sso.enabled=false` saves memory; you can turn
   company sign-in on later in the Portal.

   ```powershell
   helm install genai4e oci://ghcr.io/genai4e-dev/charts/genai4e --version 0.11.0 -n genai4e --create-namespace --set hostname=localhost --set adminEmail=you@example.com --set sso.enabled=false --set-file license=./license.lic
   ```

3. Wait until it's ready (3 to 10 minutes the first time, while the images download):

   ```powershell
   kubectl -n genai4e-system rollout status deployment/control-plane --timeout=10m
   ```

4. Get the first admin's one-time password:

   ```powershell
   kubectl -n genai4e-system get secret genai4e-bootstrap-admin-password -o go-template="{{.data.value | base64decode}}"
   ```

5. Open **https://localhost**, click past the certificate warning (*Advanced → Continue*), and sign in
   as `you@example.com` with that password. You'll be asked to choose a new one.

## What you'll see

- Step 2 prints `STATUS: deployed` and some notes. The notes repeat steps 3 and 4.
- Step 3 ends with `deployment "control-plane" successfully rolled out`.
- After signing in you're on the Portal's Home page, with no AI providers yet. Continue with
  [First steps](README.md#first-steps).

## Stop the browser warning (optional)

The platform makes its own certificate. To trust it on this PC (Edge and Chrome):

```powershell
kubectl -n genai4e-edge get configmap genai4e-ca -o jsonpath="{.data.ca\.crt}" | Out-File -Encoding ascii genai4e-ca.crt
```

```powershell
Import-Certificate -FilePath genai4e-ca.crt -CertStoreLocation Cert:\CurrentUser\Root
```

Windows asks you to confirm. Restart the browser.

## Back up the encryption key

This prints the key as text. Keep it in a password manager, apart from any database backup:

```powershell
kubectl -n genai4e-system get secret genai4e-kek -o jsonpath="{.data.value}"
```

## If something's wrong

| You see | Do this |
|---|---|
| `Kubernetes cluster unreachable` | Kubernetes isn't on in Docker Desktop, or step 1 shows another context: `kubectl config use-context docker-desktop` |
| https://localhost doesn't answer | `kubectl -n genai4e-edge get service traefik` should show `localhost` under EXTERNAL-IP. If it says `<pending>`, something else uses port 80 or 443: stop it, then `kubectl -n genai4e-edge rollout restart deployment/traefik` |
| Step 3 times out | `kubectl get pods -A` shows what's still starting; give Docker Desktop more memory |
| You installed with another hostname | Start over (below), then install again with `hostname=localhost` |

## Start over or remove it

```powershell
helm uninstall genai4e -n genai4e
```

```powershell
kubectl delete namespace genai4e-system genai4e-edge genai4e-git genai4e-ci genai4e-data genai4e-apps-mcp genai4e-apps-rag genai4e-apps-agent
```

The second command deletes all data and the encryption key. It can't be undone.
