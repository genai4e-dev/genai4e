"""Ask a question about your documents: search them through Genai4E, then let a model answer
from what was found, with sources.

    pip install -r requirements.txt
    export GENAI4E_URL=https://ai.example.com
    export GENAI4E_KEY=gk_...                     # your key; you must be allowed to use both projects
    export GENAI4E_SEARCH_URL=$GENAI4E_URL/apps/company-docs/mcp     # the knowledge project's endpoint
    export GENAI4E_PROJECT=support-bot            # the project whose chat model answers
    export GENAI4E_MODEL=gpt-4o-mini
    python ask_docs.py "How many days of leave carry over?"

Both steps go through Genai4E: the search is a tool call, the answer is a model call, and each one
is checked, recorded and costed under its project.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Any

from fastmcp import Client
from openai import OpenAI

SYSTEM = (
    "Answer the question using only the passages below. Cite the sources you use like [1]. "
    "If the passages don't contain the answer, say you don't know."
)


async def search(client: Client, question: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Call the standard `search` tool every Genai4E knowledge project offers."""
    result = await client.call_tool("search", {"query": question, "top_k": top_k})
    return list((result.structured_content or {}).get("results", []))


def build_messages(question: str, hits: list[dict[str, Any]]) -> list[dict[str, str]]:
    passages = "\n\n".join(
        f"[{i}] {hit['source']['title']}\n{hit['text']}" for i, hit in enumerate(hits, start=1)
    )
    return [
        {"role": "system", "content": f"{SYSTEM}\n\n{passages or '(no passages found)'}"},
        {"role": "user", "content": question},
    ]


def sources(hits: list[dict[str, Any]]) -> list[str]:
    return [f"[{i}] {hit['source']['title']} (score {hit['score']})" for i, hit in enumerate(hits, start=1)]


async def main(question: str) -> None:
    url = os.environ.get("GENAI4E_URL", "http://localhost:8080").rstrip("/")
    key = os.environ.get("GENAI4E_KEY") or sys.exit("Set GENAI4E_KEY to your Genai4E key (gk_...).")
    search_url = os.environ.get("GENAI4E_SEARCH_URL") or sys.exit(
        "Set GENAI4E_SEARCH_URL to the knowledge project's endpoint, shown on its Knowledge page."
    )
    project = os.environ.get("GENAI4E_PROJECT", "support-bot")
    model = os.environ.get("GENAI4E_MODEL", "demo-fast")

    async with Client(search_url, auth=key) as tools:
        hits = await search(tools, question)

    chat = OpenAI(base_url=f"{url}/v1/projects/{project}", api_key=key)
    answer = chat.chat.completions.create(model=model, messages=build_messages(question, hits))
    print(answer.choices[0].message.content)
    print("\nSources:\n" + ("\n".join(sources(hits)) or "  (none)"))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Usage: python ask_docs.py "your question"')
    asyncio.run(main(" ".join(sys.argv[1:])))
