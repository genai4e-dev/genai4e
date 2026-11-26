"""In-memory contract tests for the sample Genai4E agent (no network or DB required)."""

import asyncio

from fastmcp import Client

from server import build_messages, load_config, mcp


def test_agent_yaml_is_valid():
    cfg = load_config()
    assert cfg["name"] == "Operations Assistant"
    assert cfg["model"]
    assert isinstance(cfg["instructions"], str) and cfg["instructions"].strip()
    assert 1 <= cfg["max_steps"] <= 50


def test_ask_tool_is_registered():
    async def go():
        async with Client(mcp) as client:
            tools = await client.list_tools()
            return [t.name for t in tools]

    assert "ask" in asyncio.run(go())


def test_ask_works_in_offline_sample_mode(monkeypatch):
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    async def go():
        async with Client(mcp) as client:
            res = await client.call_tool(
                "ask",
                {"question": "What is the status of Q4 onboarding?", "run_id": "run-demo-1"},
            )
            return res.data

    out = asyncio.run(go())
    assert out["agent"] == "Operations Assistant"
    assert out["run_id"] == "run-demo-1"
    assert out["steps"] == 1
    assert "answer" in out


def test_build_messages_includes_context():
    cfg = load_config()
    msgs = build_messages(cfg, "Summarize status", {"department": "Finance"})
    assert msgs[0]["role"] == "system"
    assert "Finance" in msgs[0]["content"]
    assert msgs[1] == {"role": "user", "content": "Summarize status"}
