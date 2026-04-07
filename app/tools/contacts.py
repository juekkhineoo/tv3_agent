"""
contacts.py — Tools for TV3 contact (address book) management.

Tools exposed:
    search_contacts — GET api/contacts/search
    get_contact     — GET api/contacts/{id}
    create_contact  — POST api/contacts
    update_contact  — PUT api/contacts/{id}
    delete_contact  — DELETE api/contacts/{id}
"""

import json

from .api_client import api_delete, api_get, api_post, api_put


def search_contacts(keyword: str) -> str:
    """Search the visitor/legal contact address book."""
    try:
        result = api_get("api/contacts/search", params={"keyword": keyword})
        if not result:
            return f"No contacts found matching '{keyword}'."
        if isinstance(result, list):
            lines = [f"**Contacts matching '{keyword}':**\n"]
            for contact in result:
                lines.append(
                    f"- ID: {contact.get('id', 'N/A')}\n"
                    f"  Name: {contact.get('name', contact.get('fullName', 'N/A'))}\n"
                    f"  Email: {contact.get('email', 'N/A')}\n"
                    f"  Phone: {contact.get('phone', contact.get('phoneNumber', 'N/A'))}\n"
                    f"  Organisation: {contact.get('organisation', contact.get('company', 'N/A'))}\n"
                )
            return "\n".join(lines)
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error searching contacts: {e}"


def get_contact(contact_id: str) -> str:
    """Get a specific contact by ID."""
    try:
        result = api_get(f"api/contacts/{contact_id}")
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error fetching contact {contact_id}: {e}"


def create_contact(name: str, email: str = "", phone: str = "", organisation: str = "") -> str:
    """Create a new contact in the address book. Requires ManageAddressBook permission."""
    body: dict = {"name": name}
    if email:
        body["email"] = email
    if phone:
        body["phone"] = phone
    if organisation:
        body["organisation"] = organisation

    try:
        result = api_post("api/contacts", body)
        return f"Contact created.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error creating contact: {e}"


def update_contact(
    contact_id: str,
    name: str = "",
    email: str = "",
    phone: str = "",
    organisation: str = "",
) -> str:
    """Update an existing contact in the address book. Requires ManageAddressBook permission."""
    body: dict = {}
    if name:
        body["name"] = name
    if email:
        body["email"] = email
    if phone:
        body["phone"] = phone
    if organisation:
        body["organisation"] = organisation

    if not body:
        return "No fields to update — please provide at least one of: name, email, phone, organisation."

    try:
        result = api_put(f"api/contacts/{contact_id}", body)
        return f"Contact {contact_id} updated.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error updating contact {contact_id}: {e}"


def delete_contact(contact_id: str) -> str:
    """Delete a contact from the address book. Requires ManageAddressBook permission."""
    try:
        result = api_delete(f"api/contacts/{contact_id}")
        return f"Contact {contact_id} deleted.\n{json.dumps(result, indent=2, default=str)}"
    except Exception as e:
        return f"Error deleting contact {contact_id}: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_contacts",
            "description": (
                "Search the visitor/legal contact address book. "
                "Matches name, email, phone, or organisation. "
                "Requires ManageAddressBook permission to create/edit; "
                "any authenticated user can search."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Search term — matches name, email, phone, or organisation.",
                    }
                },
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_contact",
            "description": "Get a specific contact by ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "contact_id": {
                        "type": "string",
                        "description": "The contact's unique ID.",
                    }
                },
                "required": ["contact_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_contact",
            "description": (
                "Create a new contact in the address book. "
                "Requires ManageAddressBook permission."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Full name of the contact (required).",
                    },
                    "email": {
                        "type": "string",
                        "description": "Email address (optional).",
                    },
                    "phone": {
                        "type": "string",
                        "description": "Phone number (optional).",
                    },
                    "organisation": {
                        "type": "string",
                        "description": "Organisation or company name (optional).",
                    },
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_contact",
            "description": (
                "Update an existing contact in the address book. "
                "Requires ManageAddressBook permission."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "contact_id": {
                        "type": "string",
                        "description": "The contact's unique ID.",
                    },
                    "name": {
                        "type": "string",
                        "description": "Updated full name (optional).",
                    },
                    "email": {
                        "type": "string",
                        "description": "Updated email (optional).",
                    },
                    "phone": {
                        "type": "string",
                        "description": "Updated phone (optional).",
                    },
                    "organisation": {
                        "type": "string",
                        "description": "Updated organisation (optional).",
                    },
                },
                "required": ["contact_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_contact",
            "description": (
                "Delete a contact from the address book. "
                "Requires ManageAddressBook permission. This action cannot be undone."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "contact_id": {
                        "type": "string",
                        "description": "The contact's unique ID.",
                    }
                },
                "required": ["contact_id"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "search_contacts": search_contacts,
    "get_contact": get_contact,
    "create_contact": create_contact,
    "update_contact": update_contact,
    "delete_contact": delete_contact,
}

ALL_TOOLS = []
