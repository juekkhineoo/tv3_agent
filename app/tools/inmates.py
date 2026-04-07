"""
inmates.py — Tools for TV3 inmate record access.

Tools exposed:
    search_inmates — GET api/inmates (with optional keyword filter)
    get_inmate     — GET api/inmates/{id}
"""

import json

from .api_client import api_get


def search_inmates(keyword: str = "", page: int = 1, page_size: int = 20) -> str:
    """Search inmate records in the TV3 system."""
    params: dict = {"page": page, "pageSize": page_size}
    if keyword:
        params["keyword"] = keyword

    try:
        result = api_get("api/inmates", params=params)
        if isinstance(result, dict):
            items = result.get("items", result.get("data", []))
            total = result.get("total", result.get("totalCount", len(items)))
        else:
            items = result
            total = len(items)

        if not items:
            return "No inmates found matching the search criteria."

        lines = [f"**Inmates (page {page}, {len(items)} of {total} total):**\n"]
        for inmate in items:
            lines.append(
                f"- ID: {inmate.get('id', 'N/A')}\n"
                f"  Name: {inmate.get('name', inmate.get('fullName', 'N/A'))}\n"
                f"  Inmate No: {inmate.get('inmateNumber', inmate.get('number', 'N/A'))}\n"
                f"  Housing: {inmate.get('housingUnit', inmate.get('location', 'N/A'))}\n"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Error searching inmates: {e}"


def get_inmate(inmate_id: str) -> str:
    """Get a specific inmate record by ID."""
    try:
        result = api_get(f"api/inmates/{inmate_id}")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching inmate {inmate_id}: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_inmates",
            "description": (
                "Search inmate records in the TV3 system. "
                "Returns a list of inmates with their ID, name, and housing information."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Optional search keyword (name, inmate number, etc.).",
                    },
                    "page": {
                        "type": "integer",
                        "description": "Page number (default 1).",
                    },
                    "page_size": {
                        "type": "integer",
                        "description": "Results per page (default 20).",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_inmate",
            "description": "Get a specific inmate record by ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "inmate_id": {
                        "type": "string",
                        "description": "The inmate's unique ID.",
                    }
                },
                "required": ["inmate_id"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "search_inmates": search_inmates,
    "get_inmate": get_inmate,
}

ALL_TOOLS = []
