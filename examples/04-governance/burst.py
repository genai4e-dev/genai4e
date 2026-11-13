"""Send a burst of requests to a Genai4E project and show what its limits do.

    export GENAI4E_KEY=gk_...
    python burst.py 10

Each line shows the HTTP status. Once a limit is reached, Genai4E answers 429 with a code that
says which limit (rate_limit_exceeded, daily_token_limit_exceeded, budget_exceeded), a message for
people, and a Retry-After header with the seconds until it resets.
"""

import json
import os
import sys
import urllib.error
import urllib.request

URL = os.environ.get("GENAI4E_URL", "http://localhost:8080").rstrip("/")
PROJECT = os.environ.get("GENAI4E_PROJECT", "support-bot")
MODEL = os.environ.get("GENAI4E_MODEL", "demo-fast")
KEY = os.environ.get("GENAI4E_KEY") or sys.exit("Set GENAI4E_KEY to a key for the project (gk_...).")


def ask(i: int) -> str:
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": f"Request {i}: say hi"}]})
    req = urllib.request.Request(
        f"{URL}/v1/projects/{PROJECT}/chat/completions",
        data=body.encode(),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            usage = json.load(resp).get("usage", {})
            return f"{resp.status} ok, {usage.get('total_tokens', '?')} tokens"
    except urllib.error.HTTPError as err:
        try:
            error = json.load(err).get("error", {})
        except ValueError:
            error = {}
        retry = err.headers.get("Retry-After")
        wait = f" (Retry-After: {retry}s)" if retry else ""
        return f"{err.code} {error.get('code', '')}{wait}: {error.get('message', err.reason)}"


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    for i in range(1, count + 1):
        print(f"{i:>3}  {ask(i)}")
