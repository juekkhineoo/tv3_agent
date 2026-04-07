"""
users.py — Tools for TV3 user and RBAC management.

Tools exposed:
    list_users       — GET api/users
    get_user         — GET api/users/{id}
    list_roles       — GET api/roles
    list_permissions — GET api/permissions
"""

import json

from .api_client import api_get


def list_users(page: int = 1, page_size: int = 50) -> str:
    """List all user accounts in the TV3 system. Requires ManageUser permission."""
    params = {"page": page, "pageSize": page_size}
    try:
        result = api_get("api/users", params=params)
        if isinstance(result, dict):
            items = result.get("items", result.get("data", []))
            total = result.get("total", result.get("totalCount", len(items)))
        else:
            items = result
            total = len(items)

        if not items:
            return "No users found."

        lines = [f"**Users (page {page}, {len(items)} of {total} total):**\n"]
        for user in items:
            lines.append(
                f"- ID: {user.get('id', 'N/A')}\n"
                f"  Username: {user.get('username', user.get('userName', 'N/A'))}\n"
                f"  Name: {user.get('name', user.get('fullName', 'N/A'))}\n"
                f"  Role: {user.get('role', user.get('roleName', 'N/A'))}\n"
                f"  Active: {user.get('isActive', user.get('active', 'N/A'))}\n"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Error listing users: {e}"


def get_user(user_id: str) -> str:
    """Get a specific user account by ID. Requires ManageUser permission."""
    try:
        result = api_get(f"api/users/{user_id}")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching user {user_id}: {e}"


def list_roles() -> str:
    """List all roles defined in the TV3 system. Requires ManageUser permission."""
    try:
        result = api_get("api/roles")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing roles: {e}"


def list_permissions() -> str:
    """
    List all permissions available in the TV3 system.

    The 10 TV3 permissions are:
    ViewLive, ViewLiveNoAudio, Playback, ControlSession, Download,
    ManageUser, ManageRoom, ManageAddressBook, OverrideRecordingPolicy,
    UpdateSessionParams.
    """
    try:
        result = api_get("api/permissions")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error listing permissions: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_users",
            "description": "List all user accounts in the TV3 system. Requires ManageUser permission.",
            "parameters": {
                "type": "object",
                "properties": {
                    "page": {
                        "type": "integer",
                        "description": "Page number (default 1).",
                    },
                    "page_size": {
                        "type": "integer",
                        "description": "Results per page (default 50).",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_user",
            "description": "Get a specific user account by ID. Requires ManageUser permission.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The user's unique ID.",
                    }
                },
                "required": ["user_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_roles",
            "description": (
                "List all roles defined in the TV3 system. "
                "Roles are collections of permissions assigned to users. "
                "Requires ManageUser permission."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_permissions",
            "description": (
                "List all permissions available in the TV3 system. "
                "The 10 permissions are: ViewLive, ViewLiveNoAudio, Playback, "
                "ControlSession, Download, ManageUser, ManageRoom, ManageAddressBook, "
                "OverrideRecordingPolicy, UpdateSessionParams."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]

TOOL_FUNCTIONS = {
    "list_users": list_users,
    "get_user": get_user,
    "list_roles": list_roles,
    "list_permissions": list_permissions,
}

ALL_TOOLS = []
