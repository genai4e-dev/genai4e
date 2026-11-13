"""Call the office helper through Genai4E, the way any app or agent would.

    export GENAI4E_KEY=gk_...                      # a key for the project
    export GENAI4E_SERVER=office-helper            # the server's address in projects (MCP Catalog)
    python client.py

Genai4E checks the key, only shows the tools this project may use, records every call, and adds
the server's own credential if it has one. Your code never sees that credential.
"""

import asyncio
import os
import sys

from fastmcp import Client

URL = os.environ.get("GENAI4E_URL", "http://localhost:8080").rstrip("/")
PROJECT = os.environ.get("GENAI4E_PROJECT", "support-bot")
SERVER = os.environ.get("GENAI4E_SERVER", "office-helper")
KEY = os.environ.get("GENAI4E_KEY")
# Set GENAI4E_MCP_URL=http://localhost:8765/mcp to talk to the server directly, without Genai4E.
ENDPOINT = os.environ.get("GENAI4E_MCP_URL") or f"{URL}/mcp/{PROJECT}/{SERVER}"


async def main() -> None:
    if KEY is None and "GENAI4E_MCP_URL" not in os.environ:
        sys.exit("Set GENAI4E_KEY to a key from your project's page in the Portal (gk_...).")
    async with Client(ENDPOINT, auth=KEY) as client:
        tools = await client.list_tools()
        print(f"{ENDPOINT} offers {len(tools)} tool(s):")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        if any(t.name == "find_office" for t in tools):
            result = await client.call_tool("find_office", {"city": "Bengaluru"})
            print("find_office(Bengaluru) ->", result.structured_content)


if __name__ == "__main__":
    asyncio.run(main())
