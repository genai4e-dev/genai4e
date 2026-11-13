# Licensing

Genai4E's images and Helm chart are public. Using them needs a **license file** from Genai4E.

## Getting one

| License | Length | How |
|---|---|---|
| Trial | 30 days | register at [genai4e.com/trial](https://genai4e.com/trial) |
| Pilot | 60 to 90 days, on your infrastructure with our help | [book a pilot](https://genai4e.com/pilot) |
| Paid | 12 months | talk to us |

## Installing and renewing

| Install | Install or renew |
|---|---|
| Laptop trial | Put it next to `compose.yaml` as `license.lic`. Renew with `cat new.lic > license.lic`. |
| Kubernetes (Helm) | `--set-file license=./license.lic` on install, and on `helm upgrade --reuse-values` to renew. |

A new license applies within about a minute, with no restart. **Settings** in the Portal shows who
it's for and when it expires. A replacement that doesn't check out never replaces a working one.

## Checked offline

A license is a signed file, checked against Genai4E's public key built into the images. Nothing is
sent anywhere, so air-gapped installs work the same way. Editing the file (other than its `#`
comment lines) makes it invalid.

## When a license runs out

| When | What happens |
|---|---|
| The last 7 days (trial), 14 (pilot) or 30 (paid) | A yellow banner in the Portal |
| 14 days after it expires (grace) | A yellow banner with the cut-off date |
| After the grace period, or with no license | **Read-only:** people can sign in and see everything, but nothing can be created or changed |

**AI requests and tool calls keep working in every case.** A late renewal never takes your teams'
apps down.
