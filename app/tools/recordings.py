"""
recordings.py — Tools for TV3 recording search and access.

Tools exposed:
    search_recordings — GET api/recordings (paginated search)
    get_recording     — GET api/recordings/{id}
"""

import json

from .api_client import api_get


def search_recordings(
    inmate_id: str = "",
    from_date: str = "",
    to_date: str = "",
    codec_id: str = "",
    page: int = 1,
    page_size: int = 20,
) -> str:
    """Search the TV3 recording archive. Requires Playback permission."""
    params: dict = {"page": page, "pageSize": page_size}
    if inmate_id:
        params["inmateId"] = inmate_id
    if from_date:
        params["from"] = from_date
    if to_date:
        params["to"] = to_date
    if codec_id:
        params["codecId"] = codec_id

    try:
        result = api_get("api/recordings", params=params)
        if isinstance(result, dict):
            items = result.get("items", result.get("data", []))
            total = result.get("total", result.get("totalCount", len(items)))
        else:
            items = result
            total = len(items)

        if not items:
            return "No recordings found matching the search criteria."

        lines = [f"**Recordings (page {page}, {len(items)} of {total} total):**\n"]
        for rec in items:
            lines.append(
                f"- ID: {rec.get('id', 'N/A')}\n"
                f"  Inmate: {rec.get('inmateName', 'N/A')} ({rec.get('inmateId', 'N/A')})\n"
                f"  Codec: {rec.get('codecName', rec.get('codecId', 'N/A'))}\n"
                f"  Start: {rec.get('startTime', 'N/A')}\n"
                f"  Duration: {rec.get('duration', 'N/A')}\n"
                f"  Status: {rec.get('status', 'N/A')}\n"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Error searching recordings: {e}"


def get_recording(recording_id: str) -> str:
    """Get a specific recording by ID, including its playback URL. Requires Playback permission."""
    try:
        result = api_get(f"api/recordings/{recording_id}")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching recording {recording_id}: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_recordings",
            "description": (
                "Search the TV3 recording archive. Recordings are created automatically "
                "when a call ends (if recording policy is enabled). Requires Playback permission."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "inmate_id": {
                        "type": "string",
                        "description": "Filter by inmate ID (optional).",
                    },
                    "from_date": {
                        "type": "string",
                        "description": "Filter by start date (ISO 8601, e.g. '2026-03-01T00:00:00') (optional).",
                    },
                    "to_date": {
                        "type": "string",
                        "description": "Filter by end date (ISO 8601) (optional).",
                    },
                    "codec_id": {
                        "type": "string",
                        "description": "Filter by codec ID (optional).",
                    },
                    "page": {
                        "type": "integer",
                        "description": "Page number (default 1).",
                    },
                    "page_size": {
                        "type": "integer",
                        "description": "Results per page (default 20, max 100).",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recording",
            "description": (
                "Get a specific recording by ID, including its playback URL. "
                "Requires Playback permission. Use Download permission to download."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "recording_id": {
                        "type": "string",
                        "description": "The recording's unique ID.",
                    }
                },
                "required": ["recording_id"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "search_recordings": search_recordings,
    "get_recording": get_recording,
}

ALL_TOOLS = []
