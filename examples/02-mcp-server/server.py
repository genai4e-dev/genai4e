"""Office helper: a small MCP server to try Genai4E's tool catalog with.

    pip install -r requirements.txt
    python server.py                 # serves http://localhost:8765/mcp

Two tools only read data (offices, holidays) and say so with `readOnlyHint`. One tool changes
data (opening a facilities request). Genai4E uses that hint to choose a safe default: in a project,
approved read-only tools start switched on, and tools that change data start switched off.
"""

import itertools
import os
from datetime import date

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse

mcp = FastMCP("office-helper")

OFFICES = {
    "bengaluru": {"address": "12 MG Road, Bengaluru 560001", "hours": "09:00-19:00 IST", "desk_booking": True},
    "london": {"address": "1 Example Street, London EC2A 1AA", "hours": "08:30-18:00 GMT", "desk_booking": True},
    "new york": {"address": "200 Sample Ave, New York, NY 10001", "hours": "08:00-18:00 ET", "desk_booking": False},
}

HOLIDAYS = {
    "IN": [("01-26", "Republic Day"), ("08-15", "Independence Day"), ("10-02", "Gandhi Jayanti")],
    "GB": [("01-01", "New Year's Day"), ("12-25", "Christmas Day"), ("12-26", "Boxing Day")],
    "US": [("01-01", "New Year's Day"), ("07-04", "Independence Day"), ("12-25", "Christmas Day")],
}

_ticket_ids = itertools.count(1001)
TICKETS: dict[int, dict[str, str]] = {}


@mcp.tool(annotations={"readOnlyHint": True})
def find_office(city: str) -> dict:
    """Address, opening hours and desk booking for one of our offices, by city name."""
    office = OFFICES.get(city.strip().lower())
    if office is None:
        return {"found": False, "cities": sorted(c.title() for c in OFFICES)}
    return {"found": True, "city": city.strip().title(), **office}


@mcp.tool(annotations={"readOnlyHint": True})
def list_holidays(country: str, year: int | None = None) -> dict:
    """Public holidays our offices close for, by ISO country code (IN, GB or US)."""
    year = year or date.today().year
    code = country.strip().upper()
    days = [{"date": f"{year}-{md}", "name": name} for md, name in HOLIDAYS.get(code, [])]
    return {"country": code, "year": year, "holidays": days}


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
def open_facilities_request(city: str, summary: str) -> dict:
    """Open a facilities request (a broken chair, a meeting room problem) for an office."""
    ticket_id = next(_ticket_ids)
    TICKETS[ticket_id] = {"city": city, "summary": summary, "status": "open"}
    return {"ticket": ticket_id, "status": "open"}


@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(_: Request) -> PlainTextResponse:
    """Liveness check (Genai4E uses it when it runs this server for you)."""
    return PlainTextResponse("ok")


if __name__ == "__main__":
    # On Genai4E's Kubernetes apps, PORT comes from genai4e.yaml. On your machine, 8765 by default.
    mcp.run(transport="http", host="0.0.0.0", port=int(os.environ.get("PORT", "8765")), path="/mcp")
