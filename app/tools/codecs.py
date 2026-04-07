"""
codecs.py — Tools for TV3 codec and location queries.

Tools exposed:
    list_codecs          — GET api/codecs
    list_codec_locations — GET api/codeclocations
    list_institutions    — GET api/institutions
    list_clusters        — GET api/clusterlocations
    list_rooms           — GET api/roomlocations
"""

import json

from .api_client import api_get


def list_codecs() -> str:
    """
    List all registered video codecs in the TV3 system.

    Returns each codec with its name, IP address, type (Cisco SX/MX, RoomOS, RMB),
    cluster assignment, and current availability status.
    """
    try:
        result = api_get("api/codecs")
        if not result:
            return "No codecs registered."
        if isinstance(result, list):
            lines = ["**Registered Codecs:**\n"]
            for codec in result:
                lines.append(
                    f"- ID: {codec.get('id', 'N/A')}\n"
                    f"  Name: {codec.get('name', 'N/A')}\n"
                    f"  IP: {codec.get('ipAddress', codec.get('ip', 'N/A'))}\n"
                    f"  Type: {codec.get('type', codec.get('codecType', 'N/A'))}\n"
                    f"  Cluster: {codec.get('clusterName', codec.get('clusterId', 'N/A'))}\n"
                    f"  Status: {codec.get('status', 'N/A')}\n"
                )
            return "\n".join(lines)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing codecs: {e}"


def list_codec_locations() -> str:
    """List codec location assignments — which codec is in which room."""
    try:
        result = api_get("api/codeclocations")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing codec locations: {e}"


def list_institutions() -> str:
    """List all institutions (facilities) configured in the TV3 system."""
    try:
        result = api_get("api/institutions")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing institutions: {e}"


def list_clusters() -> str:
    """List all cluster locations (groups of rooms within an institution)."""
    try:
        result = api_get("api/clusterlocations")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing clusters: {e}"


def list_rooms() -> str:
    """List all room locations with their assigned codecs."""
    try:
        result = api_get("api/roomlocations")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing rooms: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_codecs",
            "description": (
                "List all registered video codecs in the TV3 system. "
                "Returns each codec with name, IP address, type (Cisco SX/MX, RoomOS, RMB), "
                "cluster assignment, and availability status."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_codec_locations",
            "description": (
                "List codec location assignments — which codec is in which room. "
                "Returns the codec-to-room mapping including institution, cluster, and room details."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_institutions",
            "description": (
                "List all institutions (facilities) configured in the TV3 system. "
                "Location hierarchy: Institution → Cluster → Room."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_clusters",
            "description": (
                "List all cluster locations (groups of rooms within an institution). "
                "Location hierarchy: Institution → Cluster → Room."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_rooms",
            "description": (
                "List all room locations with their assigned codecs. "
                "Each room corresponds to a visitation room with a video codec. "
                "Location hierarchy: Institution → Cluster → Room."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]

TOOL_FUNCTIONS = {
    "list_codecs": list_codecs,
    "list_codec_locations": list_codec_locations,
    "list_institutions": list_institutions,
    "list_clusters": list_clusters,
    "list_rooms": list_rooms,
}

ALL_TOOLS = []
