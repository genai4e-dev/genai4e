"""Run with: pytest -q (from this folder). Uses FastMCP's in-memory client: no network."""

import asyncio

from fastmcp import Client

from server import mcp


def call(name: str, args: dict):
    async def go():
        async with Client(mcp) as client:
            return (await client.call_tool(name, args)).data

    return asyncio.run(go())


def test_tools_are_listed_with_hints():
    async def go():
        async with Client(mcp) as client:
            return {t.name: t.annotations.readOnlyHint for t in await client.list_tools()}

    assert asyncio.run(go()) == {"find_office": True, "list_holidays": True, "open_facilities_request": False}


def test_find_office():
    assert call("find_office", {"city": "Bengaluru"})["found"] is True
    assert call("find_office", {"city": "Paris"})["found"] is False


def test_list_holidays():
    days = call("list_holidays", {"country": "in", "year": 2027})["holidays"]
    assert {"date": "2027-08-15", "name": "Independence Day"} in days


def test_open_facilities_request():
    assert call("open_facilities_request", {"city": "London", "summary": "Room 3 projector"})["status"] == "open"
