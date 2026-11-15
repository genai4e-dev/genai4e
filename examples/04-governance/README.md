# Example 4: governance in 10 minutes

The part your security, finance and compliance teams care about. In ten minutes on the
[laptop trial](../../quickstart/laptop/) you'll stop a project at its budget, hit a rate limit, watch
a back-up model take over during an outage, and check the tamper-evident audit log and a compliance
report.

## Before you start

- The laptop trial running and signed in as the admin (`admin@example.com` / `demo-password-2026`).
  On your own install, use any project and model.
- A key for **Support bot** (**Profile menu → API keys & Git → Create key**, project *Support bot*),
  and Python 3.10 or later:

```bash
cd examples/04-governance
export GENAI4E_KEY=gk_...
python burst.py 3          # 3 requests, all should say "200 ok"
```

`burst.py` sends requests one after another and prints what Genai4E answers. It uses only the
Python standard library.

## 1. Rate limits

1. Open **Projects → Support bot → Settings** and set **Requests per minute** to `5`. Save.
2. Run `python burst.py 8`:

```
  1  200 ok, 23 tokens
  ...
  5  200 ok, 23 tokens
  6  429 rate_limit_exceeded (Retry-After: 48s): ...
```

Callers get a standard `429` with a `Retry-After` header, so OpenAI SDKs back off by themselves.
Limits can also be set per model, in tokens per minute, and as a daily token allowance.

## 2. Budgets with a hard stop

1. In the same settings, clear the rate limit. Set **Monthly budget** to `$0.01`, the smallest
   allowed, which is below what Support bot has already spent this month, and tick **Pause AI when the budget is reached**.
2. Run `python burst.py 2`:

```
  1  429 budget_exceeded (Retry-After: ...): This project reached its monthly budget, so AI requests are paused until next month. ...
```

3. Open **Usage & Cost**. Budgets and alerts are listed per project. *Finance AI* has already
   passed 80% of its budget, so its alert fired.
4. Put the budget back (clear it or untick the hard stop) before you go on.

Without the hard stop, a budget only alerts: requests keep working and owners are told.

## 3. Back-up models during an outage

Run the [chatbot](../01-chatbot/) with `GENAI4E_MODEL=always-on`. *Always on* is a smart model: it
sends each request to *Demo Flaky*, which always fails, and *Demo Smart* answers instead.

In **Projects → Support bot → Activity**, open the request: it says **Answered by a backup model**,
and the steps show the failed attempt and the one that answered, each with its time and cost.

Back-up models only take over during outages (provider errors, timeouts). A request that's refused
for its content is never sent somewhere else, and nothing is retried once an answer has started.

## 4. Who did what: the audit log

1. Open **Audit & Evidence**. The activity log already has your changes from steps 1 and 2:
   *Changed project settings*, by you, with what changed.
2. Click **Check the seal**. Every entry is chained to the one before with a cryptographic seal, so
   a changed or deleted entry, even one edited directly in the database, shows up as a break.
3. Export the log (CSV or JSON Lines) for your SIEM or auditors.

Keys, passwords and prompt text never appear in the audit log.

## 5. Evidence for auditors

- **Compliance report:** **Projects → Finance AI → Compliance report**. It covers the project's purpose,
  risk level, the kinds of data it handles, who has access, its models and limits, and the audit
  seal, on one printable page.
- **AI inventory:** in **Audit & Evidence**, every project with its owner, models, risk level and
  data categories. It's the list most AI regulations ask you to keep.
- **Access review:** who can do what in each project, to sign off each quarter.

## 6. Single sign-on (Kubernetes installs)

Installs from the Helm chart include single sign-on: people sign in with your company account, and
groups in your identity provider become roles in Genai4E. Password sign-in can be limited to
admins as a break-glass account. See **Profile menu → Settings** in the Portal once you're on Kubernetes.

## What you've seen

| Control | Where | Who it's for |
|---|---|---|
| Rate and token limits | project settings | platform teams |
| Budgets, alerts, hard stops | project settings, Usage & Cost | finance |
| Back-up models | Profile menu → AI Providers → smart models | platform teams |
| Tamper-evident audit log | Profile menu → Audit & Evidence | security |
| Compliance report, AI inventory, access review | Profile menu → Audit & Evidence, project Compliance | compliance, auditors |
