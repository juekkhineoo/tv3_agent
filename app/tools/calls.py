"""
calls.py — Tools for TV3 call lifecycle management.

The TV3 call lifecycle follows this state machine:
    (none) → schedule → [Start command] → Active → [Pause ↔ Resume] → End
                     └────────────────────────────────────────────→ Cancel

Tools exposed:
    list_scheduled_calls  — GET  api/schedules/{from}/{to}
    create_call           — POST api/calls              (Scheduler)
    send_call_command     — POST api/callcommands        (Start/Pause/Resume/End)
    cancel_call           — DELETE api/calls/{id}        (Scheduler)
    intervene_call        — POST api/callintervenecommands
    leave_intervention    — DELETE api/callintervenecommands/{callId}
"""

import json

from .api_client import api_delete, api_get, api_post, sched_delete, sched_get, sched_post


def list_scheduled_calls(from_datetime: str, to_datetime: str) -> str:
    """List all scheduled calls within a date/time range."""
    try:
        result = sched_get(f"api/schedules/{from_datetime}/{to_datetime}")
        if not result:
            return f"No scheduled calls between {from_datetime} and {to_datetime}."
        if isinstance(result, list):
            lines = [f"**Scheduled Calls ({from_datetime} → {to_datetime}):**\n"]
            for call in result:
                lines.append(
                    f"- ID: {call.get('id', 'N/A')}\n"
                    f"  Inmate: {call.get('inmateName', 'N/A')} ({call.get('inmateId', 'N/A')})\n"
                    f"  Codec: {call.get('codecName', call.get('codecId', 'N/A'))}\n"
                    f"  Start: {call.get('scheduledStart', call.get('startTime', 'N/A'))}\n"
                    f"  End: {call.get('scheduledEnd', call.get('endTime', 'N/A'))}\n"
                    f"  Status: {call.get('status', 'N/A')}\n"
                )
            return "\n".join(lines)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing scheduled calls: {e}"


def create_call(
    inmate_id: str,
    codec_id: str,
    scheduled_start: str,
    scheduled_end: str,
    contact_id: str = "",
) -> str:
    """Schedule a new call in the TV3 Scheduler."""
    body: dict = {
        "inmateId": inmate_id,
        "codecId": codec_id,
        "scheduledStart": scheduled_start,
        "scheduledEnd": scheduled_end,
    }
    if contact_id:
        body["contactId"] = contact_id

    try:
        result = sched_post("api/calls", body)
        return f"Call scheduled.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error creating call: {e}"


def send_call_command(call_id: str, action: str) -> str:
    """Send a command to an active call to control its state."""
    valid_actions = {"Start", "Pause", "Resume", "End"}
    if action not in valid_actions:
        return f"Invalid action '{action}'. Must be one of: {', '.join(valid_actions)}."

    body = {"callId": call_id, "action": action}
    try:
        result = api_post("api/callcommands", body)
        return f"Command '{action}' sent to call {call_id}.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error sending command '{action}' to call {call_id}: {e}"


def cancel_call(call_id: str) -> str:
    """Cancel a scheduled or active call (cannot be undone)."""
    try:
        result = sched_delete(f"api/calls/{call_id}")
        return f"Call {call_id} cancelled.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error cancelling call {call_id}: {e}"


def intervene_call(call_id: str) -> str:
    """Join an active call as a silent observer (operator intervention)."""
    body = {"callId": call_id}
    try:
        result = api_post("api/callintervenecommands", body)
        return f"Joined call {call_id} as observer.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error joining call {call_id}: {e}"


def leave_intervention(call_id: str) -> str:
    """Leave an active call intervention (stop observing)."""
    try:
        result = api_delete(f"api/callintervenecommands/{call_id}")
        return f"Left intervention on call {call_id}.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error leaving intervention on call {call_id}: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_scheduled_calls",
            "description": (
                "List all scheduled calls within a date/time range. "
                "Returns a table of calls with inmate, codec, scheduled time, and status."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "from_datetime": {
                        "type": "string",
                        "description": "Start of range in ISO 8601 format, e.g. '2026-04-01T00:00:00'.",
                    },
                    "to_datetime": {
                        "type": "string",
                        "description": "End of range in ISO 8601 format, e.g. '2026-04-02T00:00:00'.",
                    },
                },
                "required": ["from_datetime", "to_datetime"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_call",
            "description": "Schedule a new call in the TV3 Scheduler.",
            "parameters": {
                "type": "object",
                "properties": {
                    "inmate_id": {
                        "type": "string",
                        "description": "The inmate's ID (from search_inmates).",
                    },
                    "codec_id": {
                        "type": "string",
                        "description": "The codec's ID (from list_codecs) to assign for the call.",
                    },
                    "scheduled_start": {
                        "type": "string",
                        "description": "ISO 8601 start time, e.g. '2026-04-03T10:00:00'.",
                    },
                    "scheduled_end": {
                        "type": "string",
                        "description": "ISO 8601 end time, e.g. '2026-04-03T10:30:00'.",
                    },
                    "contact_id": {
                        "type": "string",
                        "description": "Optional visitor contact ID (from search_contacts).",
                    },
                },
                "required": ["inmate_id", "codec_id", "scheduled_start", "scheduled_end"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_call_command",
            "description": (
                "Send a command to an active call to control its state. "
                "Requires ControlSession permission."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "call_id": {
                        "type": "string",
                        "description": "The ID of the call to control.",
                    },
                    "action": {
                        "type": "string",
                        "enum": ["Start", "Pause", "Resume", "End"],
                        "description": "The command to send.",
                    },
                },
                "required": ["call_id", "action"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_call",
            "description": (
                "Cancel a scheduled or active call. "
                "This permanently cancels the call (cannot be undone). "
                "Use send_call_command with action='End' to end a call gracefully."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "call_id": {
                        "type": "string",
                        "description": "The ID of the call to cancel.",
                    }
                },
                "required": ["call_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "intervene_call",
            "description": (
                "Join an active call as a silent observer (operator intervention). "
                "The operator can monitor audio/video but participants are not notified. "
                "Requires ViewLive permission."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "call_id": {
                        "type": "string",
                        "description": "The ID of the active call to join.",
                    }
                },
                "required": ["call_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "leave_intervention",
            "description": "Leave an active call intervention (stop observing).",
            "parameters": {
                "type": "object",
                "properties": {
                    "call_id": {
                        "type": "string",
                        "description": "The ID of the call to stop observing.",
                    }
                },
                "required": ["call_id"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "list_scheduled_calls": list_scheduled_calls,
    "create_call": create_call,
    "send_call_command": send_call_command,
    "cancel_call": cancel_call,
    "intervene_call": intervene_call,
    "leave_intervention": leave_intervention,
}

ALL_TOOLS = []
