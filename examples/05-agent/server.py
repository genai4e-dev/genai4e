"""Minimal Apache-2.0 sample illustrating the Genai4E Autonomous Agent contract.

Exposes:
  - MCP tool `ask(question, run_id, context)` on `/mcp`
  - Liveness check `GET /healthz`

In Genai4E Kubernetes deployments, `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `GENAI4E_MCP_URL`,
and `PORT` are injected automatically by the platform.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from fastmcp import FastMCP
from openai import OpenAI
from starlette.requests import Request
from starlette.responses import PlainTextResponse

CONFIG_PATH = Path(__file__).parent / "agent.yaml"


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Load and validate the minimal agent.yaml structure."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError("agent.yaml must be a YAML mapping.")
    for field in ("name", "instructions", "model"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"agent.yaml must specify a non-empty '{field}'.")
    return data


def build_messages(config: dict[str, Any], question: str, context: dict[str, Any] | None = None) -> list[dict[str, str]]:
    """Build the system + user messages sent to Genai4E's /v1 endpoint."""
    system = config["instructions"].strip()
    if context:
        system = f"{system}\n\nAdditional context: {context}"
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": question.strip()},
    ]


mcp = FastMCP("operations-assistant")


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
def ask(
    question: str,
    run_id: str | None = None,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Answer a question or perform a governed task using this project's configured model."""
    config = load_config()
    messages = build_messages(config, question, context)

    base_url = os.environ.get("OPENAI_BASE_URL")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not base_url or not api_key:
        # Allows local smoke runs without live credentials.
        return {
            "agent": config["name"],
            "model": config["model"],
            "run_id": run_id,
            "answer": (
                f"[offline sample mode] Configured to answer using model '{config['model']}'. "
                "Set OPENAI_BASE_URL and OPENAI_API_KEY (injected automatically on Genai4E) for live responses."
            ),
            "steps": 1,
        }

    extra_headers: dict[str, str] = {}
    if run_id:
        # Forward the run identifier so Genai4E links model calls to this run in the Runs view.
        extra_headers["x-genai4e-run"] = run_id

    client = OpenAI(base_url=base_url, api_key=api_key)
    response = client.chat.completions.create(
        model=config["model"],
        messages=messages,  # type: ignore[arg-type]
        extra_headers=extra_headers or None,
    )
    answer = response.choices[0].message.content or ""
    return {
        "agent": config["name"],
        "model": config["model"],
        "run_id": run_id,
        "answer": answer,
        "steps": 1,
    }


@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(_: Request) -> PlainTextResponse:
    """Liveness/readiness endpoint checked by Genai4E during Kubernetes rollouts."""
    return PlainTextResponse("ok")


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8080")),
        path="/mcp",
    )
