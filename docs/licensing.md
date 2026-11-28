# Licensing

Genai4E's images and Helm chart are public. Using them needs a **license file** from Genai4E.

## Getting one

| License | Length | For | How |
|---|---|---|---|
| Trial | 30 days | up to 5 people | sign in with GitHub at [genai4e.com/trial](https://genai4e.com/trial) and click **Send my license file**; it arrives by email straight away. Need more time? [Ask us](https://genai4e.com/#demo) |
| Pilot | 60 to 90 days | more people, on your infrastructure with our help | [book a call](https://genai4e.com/#demo) |
| Paid | 12 months | your whole company | [talk to us](https://genai4e.com/#demo) |

## Installing and renewing

| Install | Install or renew |
|---|---|
| Any install | An admin signs in and opens **Profile menu → License → Install license** (paste the file or choose it). |
| Kubernetes (Helm) | `--set-file license=./license.lic` on `helm install`, and on `helm upgrade --reuse-values` to renew. |
| Laptop trial | Put it next to `compose.yaml` as `license.lic`. Renew with `cat new.lic > license.lic`. |

A new license applies within about a minute, with no restart. **Profile menu → License** shows who
it's for, the plan, when it expires, and each limit with today's usage. A replacement that doesn't
check out never replaces a working one.

## Checked offline

A license is a signed file, checked against Genai4E's public key built into the images. Nothing is
sent anywhere, so air-gapped installs work the same way. Editing the file (other than its `#`
comment lines) makes it invalid.

## When a license runs out

| When | What happens |
|---|---|
| The last 30 days (free and paid), 14 (pilot) | A banner in the Portal |
| 14 days after it expires (grace) | A banner with the cut-off date; everything still works |
| After the grace period, or with no license | **Genai4E can't be used:** the Portal, AI requests (`/v1`) and tool calls (`/mcp`) are refused. Only signing in and the License page work, so an admin can install a new license |

Renew before the grace period ends: once it's over, your teams' AI requests and tools stop until
a new license is installed (no restart needed when it is).
