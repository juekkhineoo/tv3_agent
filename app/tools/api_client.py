"""
api_client.py — Shared HTTP client for the TV3 SystemManager and Scheduler APIs.

The TV3 APIs use Windows authentication (NTLM). This client uses the
`requests` library with `requests_ntlm` for NTLM auth, wrapped in a thin
synchronous interface that mirrors the httpx-based api_get/api_post pattern
from courtlink2-agent.

Environment variables:
    TV3_API_URL         — SystemManager base URL, e.g. http://localhost
    TV3_SCHEDULER_URL   — Scheduler base URL, e.g. http://localhost:5001
    TV3_API_USER        — Windows domain user, e.g. DOMAIN\\user or just user
    TV3_API_PASSWORD    — Windows password (or leave empty to use current Windows identity)
"""

import json as _json
import os

import requests
from requests_ntlm import HttpNtlmAuth

_SM_BASE = os.environ.get("TV3_API_URL", "http://localhost").rstrip("/")
_SCHED_BASE = os.environ.get("TV3_SCHEDULER_URL", "http://localhost:5001").rstrip("/")
_USER = os.environ.get("TV3_API_USER", "")
_PASSWORD = os.environ.get("TV3_API_PASSWORD", "")

_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
}

_TIMEOUT = 15.0


def _auth() -> HttpNtlmAuth | None:
    """Return NTLM auth if credentials are configured, else None (use current identity)."""
    if _USER and _PASSWORD:
        return HttpNtlmAuth(_USER, _PASSWORD)
    return None


class ApiError(Exception):
    """Raised when the TV3 API returns a non-2xx response."""

    def __init__(self, status_code: int, method: str, path: str, body: str) -> None:
        self.status_code = status_code
        self.method = method
        self.path = path
        self.body = body
        super().__init__(
            f"HTTP {status_code} {method} {path} — {body[:400] if body else '(empty body)'}"
        )


def _raise_for_status(r: requests.Response, method: str, path: str) -> None:
    """Raise ApiError with the response body included."""
    if not r.ok:
        body = r.text or ""
        raise ApiError(r.status_code, method, path, body)


# ── SystemManager helpers ──────────────────────────────────────────────────────


def api_get(path: str, params: dict | None = None) -> dict | list:
    url = f"{_SM_BASE}/{path.lstrip('/')}"
    r = requests.get(url, params=params, headers=_HEADERS, auth=_auth(), timeout=_TIMEOUT)
    _raise_for_status(r, "GET", path)
    return r.json()


def api_post(path: str, body: dict | None = None) -> dict | list:
    url = f"{_SM_BASE}/{path.lstrip('/')}"
    r = requests.post(url, data=_json.dumps(body or {}), headers=_HEADERS, auth=_auth(), timeout=_TIMEOUT)
    _raise_for_status(r, "POST", path)
    return r.json() if r.content else {}


def api_put(path: str, body: dict | None = None, params: dict | None = None) -> dict | list:
    url = f"{_SM_BASE}/{path.lstrip('/')}"
    r = requests.put(url, data=_json.dumps(body or {}), params=params, headers=_HEADERS, auth=_auth(), timeout=_TIMEOUT)
    _raise_for_status(r, "PUT", path)
    return r.json() if r.content else {}


def api_delete(path: str) -> dict:
    url = f"{_SM_BASE}/{path.lstrip('/')}"
    r = requests.delete(url, headers=_HEADERS, auth=_auth(), timeout=_TIMEOUT)
    _raise_for_status(r, "DELETE", path)
    return r.json() if r.content else {}


# ── Scheduler helpers ──────────────────────────────────────────────────────────


def sched_get(path: str, params: dict | None = None) -> dict | list:
    url = f"{_SCHED_BASE}/{path.lstrip('/')}"
    r = requests.get(url, params=params, headers=_HEADERS, auth=_auth(), timeout=_TIMEOUT)
    _raise_for_status(r, "GET", path)
    return r.json()


def sched_post(path: str, body: dict | None = None) -> dict | list:
    url = f"{_SCHED_BASE}/{path.lstrip('/')}"
    r = requests.post(url, data=_json.dumps(body or {}), headers=_HEADERS, auth=_auth(), timeout=_TIMEOUT)
    _raise_for_status(r, "POST", path)
    return r.json() if r.content else {}


def sched_delete(path: str) -> dict:
    url = f"{_SCHED_BASE}/{path.lstrip('/')}"
    r = requests.delete(url, headers=_HEADERS, auth=_auth(), timeout=_TIMEOUT)
    _raise_for_status(r, "DELETE", path)
    return r.json() if r.content else {}
