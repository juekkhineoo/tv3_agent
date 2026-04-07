"""
live_monitor.py — Tool for TV3 live call monitoring.

Tools exposed:
    get_live_calls — GET api/livemonitorcalls
"""

import json

from .api_client import api_get


def get_live_calls() -> str:
    """
    Get all currently active/live calls in the TV3 system.

    Returns each call with its status, assigned codec, inmate details,
    scheduled time, and a livestream URL (WHEP endpoint for WebRTC viewing).

    Requires ViewLive or ViewLiveNoAudio permission on the operator account.
    """
    try:
        result = api_get("api/livemonitorcalls")
        if not result:
            return "No live calls currently active."
        if isinstance(result, list):
            lines = ["**Active Live Calls:**\n"]
            for call in result:
                lines.append(
                    f"- Call ID: {call.get('id', 'N/A')}\n"
                    f"  Codec: {call.get('codecName', call.get('codecId', 'N/A'))}\n"
                    f"  Inmate: {call.get('inmateName', 'N/A')} ({call.get('inmateId', 'N/A')})\n"
                    f"  Status: {call.get('status', 'N/A')}\n"
                    f"  Start: {call.get('startTime', 'N/A')}\n"
                    f"  Livestream URL: {call.get('livestreamUrl', 'N/A')}\n"
                )
            return "\n".join(lines)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching live calls: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_live_calls",
            "description": (
                "Get all currently active/live calls in the TV3 system. "
                "Returns each call with its status, codec, inmate details, and a "
                "livestream URL (WHEP endpoint for WebRTC viewing). "
                "Requires ViewLive or ViewLiveNoAudio permission."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    }
]

TOOL_FUNCTIONS = {
    "get_live_calls": get_live_calls,
}

ALL_TOOLS = []
