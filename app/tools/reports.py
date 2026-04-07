"""
reports.py — Tools for TV3 reporting.

Tools exposed:
    get_utilisation_report  — GET api/utilisationreport
    get_televisit_report    — GET api/televisitreport
    get_system_downtimes    — GET api/systemdowntimes
"""

import json

from .api_client import api_get


def get_utilisation_report(from_date: str, to_date: str) -> str:
    """Get the codec utilisation report for a date range."""
    params = {"from": from_date, "to": to_date}
    try:
        result = api_get("api/utilisationreport", params=params)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching utilisation report: {e}"


def get_televisit_report(from_date: str, to_date: str) -> str:
    """Get the TeleVisit call statistics report for a date range."""
    params = {"from": from_date, "to": to_date}
    try:
        result = api_get("api/televisitreport", params=params)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching TeleVisit report: {e}"


def get_system_downtimes(from_date: str, to_date: str) -> str:
    """Get system downtime events in a date range."""
    params = {"from": from_date, "to": to_date}
    try:
        result = api_get("api/systemdowntimes", params=params)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching system downtimes: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_utilisation_report",
            "description": (
                "Get the codec utilisation report for a date range. "
                "Shows how many calls each codec handled, total duration, "
                "and utilisation percentage within the reporting period."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "from_date": {
                        "type": "string",
                        "description": "Start date in ISO 8601 format, e.g. '2026-03-01T00:00:00'.",
                    },
                    "to_date": {
                        "type": "string",
                        "description": "End date in ISO 8601 format, e.g. '2026-04-01T00:00:00'.",
                    },
                },
                "required": ["from_date", "to_date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_televisit_report",
            "description": (
                "Get the TeleVisit call statistics report for a date range. "
                "Shows completed calls, total and average call durations, "
                "participant counts, and breakdown by codec/cluster."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "from_date": {
                        "type": "string",
                        "description": "Start date in ISO 8601 format, e.g. '2026-03-01T00:00:00'.",
                    },
                    "to_date": {
                        "type": "string",
                        "description": "End date in ISO 8601 format, e.g. '2026-04-01T00:00:00'.",
                    },
                },
                "required": ["from_date", "to_date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_downtimes",
            "description": (
                "Get system downtime events in a date range. "
                "Lists periods where the TV3 system (or individual codecs) were unavailable, "
                "with start/end times and reasons where recorded."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "from_date": {
                        "type": "string",
                        "description": "Start date in ISO 8601 format, e.g. '2026-03-01T00:00:00'.",
                    },
                    "to_date": {
                        "type": "string",
                        "description": "End date in ISO 8601 format, e.g. '2026-04-01T00:00:00'.",
                    },
                },
                "required": ["from_date", "to_date"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "get_utilisation_report": get_utilisation_report,
    "get_televisit_report": get_televisit_report,
    "get_system_downtimes": get_system_downtimes,
}

ALL_TOOLS = []
