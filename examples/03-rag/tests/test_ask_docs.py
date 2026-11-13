"""Run with: pytest -q (from this folder). A stand-in knowledge server in memory: no network."""

import asyncio

from fastmcp import Client, FastMCP

import ask_docs
from ask_docs import build_messages, sources

fake = FastMCP("fake-knowledge")


@fake.tool(name="search", annotations={"readOnlyHint": True})
def fake_search(query: str, top_k: int = 5) -> dict:
    """Same shape as a Genai4E knowledge project's `search` tool."""
    return {
        "results": [
            {
                "text": "Up to 10 unused days carry over to the next year.",
                "score": 0.91,
                "source": {"document_id": "d1", "title": "Leave policy", "uri": None},
                "metadata": {},
            }
        ][:top_k]
    }



def test_search_reads_the_standard_shape():
    async def go():
        async with Client(fake) as client:
            return await ask_docs.search(client, "carry over?")

    hits = asyncio.run(go())
    assert hits[0]["source"]["title"] == "Leave policy"


def test_messages_carry_numbered_passages():
    hits = [{"text": "10 days carry over.", "score": 0.9, "source": {"title": "Leave policy"}}]
    system, user = build_messages("How many days?", hits)
    assert "[1] Leave policy\n10 days carry over." in system["content"]
    assert user == {"role": "user", "content": "How many days?"}
    assert sources(hits) == ["[1] Leave policy (score 0.9)"]


def test_no_hits_says_so():
    system, _ = build_messages("Anything?", [])
    assert "(no passages found)" in system["content"]
