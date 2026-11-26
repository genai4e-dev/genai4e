"""Call a governed MCP tool through Genai4E and handle OAuth (-32001),
HITL approval (-32002), and guardrail (-32602) responses cleanly.

Uses only the Python standard library.

Usage:
    export GENAI4E_URL=https://ai.example.com
    export GENAI4E_KEY=gk_...
    export GENAI4E_PROJECT=support-bot
    export GENAI4E_SERVER=google-workspace
    python call_governed_tool.py gmail_send_message '{"to":"ops@company.com","subject":"Hi","body":"Done"}'
"""

from __future__ import annotations

import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from typing import Any

OAUTH_REQUIRED = -32001
APPROVAL_REQUIRED = -32002
INVALID_PARAMS = -32602
METHOD_NOT_FOUND = -32601


def post_jsonrpc(url: str, key: str, method: str, params: dict[str, Any]) -> dict[str, Any]:
    """Send a single Streamable HTTP MCP JSON-RPC request."""
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    ca_file = os.environ.get("SSL_CERT_FILE")
    ctx = ssl.create_default_context(cafile=ca_file) if ca_file else ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {body}") from exc

    # Handle either plain JSON or SSE-wrapped JSON-RPC responses
    for line in raw.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip())
    return json.loads(raw)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print('Usage: python call_governed_tool.py <tool_name> \'{"arg":"value"}\'', file=sys.stderr)
        return 2

    url_base = os.environ.get("GENAI4E_URL", "http://localhost:8080").rstrip("/")
    key = os.environ.get("GENAI4E_KEY")
    project = os.environ.get("GENAI4E_PROJECT", "support-bot")
    server = os.environ.get("GENAI4E_SERVER", "google-workspace")
    if not key:
        print("Set GENAI4E_KEY to your Genai4E key (Profile -> Developer -> Create key).", file=sys.stderr)
        return 2

    tool_name = argv[1]
    arguments = json.loads(argv[2]) if len(argv) > 2 else {}
    endpoint = f"{url_base}/mcp/{project}/{server}"

    response = post_jsonrpc(endpoint, key, "tools/call", {"name": tool_name, "arguments": arguments})

    if "error" in response:
        err = response["error"]
        code = err.get("code")
        msg = err.get("message", "")
        if code == OAUTH_REQUIRED:
            print(f"[OAUTH REQUIRED -32001]\n{msg}")
            print("Connect your account in the Portal, then re-run this exact command.")
            return 10
        if code == APPROVAL_REQUIRED:
            print(f"[HUMAN APPROVAL REQUIRED -32002]\n{msg}")
            print("Once a project owner or admin approves it in the Portal, re-run this EXACT command within 15 min.")
            return 11
        if code == INVALID_PARAMS:
            print(f"[BLOCKED BY GUARDRAIL / INVALID PARAMS -32602]\n{msg}")
            return 12
        if code == METHOD_NOT_FOUND:
            print(f"[TOOL NOT ALLOWED -32601]\n{msg}")
            return 13
        print(f"[MCP ERROR {code}]\n{msg}")
        return 1

    print("[OK]")
    print(json.dumps(response.get("result"), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
