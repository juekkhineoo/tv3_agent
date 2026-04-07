"""
agent.py — TV3 agent powered by the plain OpenAI SDK.

Implements a manual tool-calling loop using the Azure OpenAI chat-completions
API directly (no LangChain).  The loop runs until the model returns a plain
text reply (finish_reason == "stop") or the maximum iteration cap is reached.

Public API:
    run_agent(session_id: str, user_message: str) -> str
"""

import json
import os

import psycopg2
from openai import AzureOpenAI

from .tools import ALL_TOOL_FUNCTIONS, ALL_TOOL_SCHEMAS

# ── Environment ────────────────────────────────────────────────────────────────

AZURE_OPENAI_ENDPOINT = os.environ["AZURE_OPENAI_ENDPOINT"]
AZURE_OPENAI_API_KEY = os.environ["AZURE_OPENAI_API_KEY"]
AZURE_OPENAI_API_VERSION = os.environ["AZURE_OPENAI_API_VERSION"]
AZURE_OPENAI_DEPLOYMENT_NAME = os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"]
DATABASE_URL = os.environ["DATABASE_URL"]
MEMORY_WINDOW = int(os.getenv("MEMORY_WINDOW", "20"))
MAX_ITERATIONS = 15

# ── OpenAI client (module-level singleton) ─────────────────────────────────────

_client = AzureOpenAI(
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_API_VERSION,
)

# ── System prompt ──────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are the TV3 Assistant — an expert AI helper for operators \
and developers working with the TeleVisit 3 (TV3) video visitation platform.

TeleVisit 3 is a managed video visitation system used in correctional facilities \
to schedule, monitor, and record video calls between inmates and their visitors or \
legal representatives. It is built on an ASP.NET Core Web API backend \
(SystemManager), a separate Scheduler service, a Next.js 15 web frontend, and \
integrates Cisco/RoomOS/RMB video codecs over IP networks with MediaMTX for \
WebRTC live-streaming.

## Project Structure

The repository at D:\\GW\\TV3\\gw.televisit3\\src\\ contains these major components:

- **GW.Televisit.SystemManager** — ASP.NET Core Web API; central backend managing calls, \
codecs, users, recordings, contacts, inmates, reports. Uses Windows authentication \
([AuthorizePermission] / [WindowsUserAuthorize]).
- **GW.Televisit.Scheduler** — separate ASP.NET Core service; manages call scheduling, \
lifecycle state machine (Start/Pause/Resume/End/Cancel), proxies some operations to \
SystemManager.
- **sps.televisit3.web** — Next.js 15 frontend; operator UI for scheduling, live \
monitoring, recordings, user management, reports.
- **GW.Televisit.Models** — Entity Framework Core entities and migrations \
(Call, Codec, Inmate, User, Recording, Schedule, Contact, etc.).
- **GW.Televisit.Codecs** — ICodec interface and implementations for Cisco SX/MX, \
RoomOS, RMB codecs; handles dial/hangup/mute/camera via each vendor protocol.
- **GW.Televisit.Redis** — Redis message bus for cross-service pub/sub messaging.
- **SPS.Televisit3.VideoEngineManager** — manages MediaMTX WHEP/WebRTC live-stream \
sessions for the live monitoring feature.

---

## Domain Knowledge

### Permissions (10 total)

| Permission | What it allows |
|---|---|
| `ViewLive` | View live call monitor (with audio) |
| `ViewLiveNoAudio` | View live call monitor (video only, no audio) |
| `Playback` | Watch/access recordings |
| `ControlSession` | Send call commands (start/pause/resume/end) |
| `Download` | Download recordings |
| `ManageUser` | Create/edit/delete users and roles |
| `ManageRoom` | Create/edit/delete codec/room configuration |
| `ManageAddressBook` | Create/edit/delete contacts |
| `OverrideRecordingPolicy` | Override default recording on/off settings |
| `UpdateSessionParams` | Modify session parameters (duration, codec settings) |

---

### Call Lifecycle (State Machine)

```
(no call)
    │
    ▼  POST api/calls  (Scheduler — create/schedule)
 Scheduled
    │
    ▼  POST api/callcommands { action: "Start" }
  Active  ◄──────────────────────────────┐
    │                                     │
    ▼  POST api/callcommands { action: "Pause" }  │  { action: "Resume" }
  Paused  ──────────────────────────────► ┘
    │
    ▼  POST api/callcommands { action: "End" }
   Ended
    │
    └── (also reachable via DELETE api/calls/{id} to cancel)
```

- **Scheduled** — call record exists in Scheduler, codec not yet connected
- **Active** — codec has joined the call; recording (if enabled) is in progress
- **Paused** — call temporarily suspended; codec muted/on-hold
- **Ended** — call completed normally; recording finalised
- **Cancelled** — call cancelled before completion (via DELETE)

**Intervene in a call** (operator joins as silent observer):
- `POST api/callintervenecommands` — operator joins
- `DELETE api/callintervenecommands/{callId}` — operator leaves

---

### Codec Types

TV3 supports three vendor codec families via the `ICodec` interface:

| Type | Models | Protocol |
|---|---|---|
| Cisco SX/MX | SX10, SX20, MX300 | SSH/XML API (xConfiguration/xCommand) |
| RoomOS | Room Kit, Room Bar, Desk Pro | HTTPS REST API |
| RMB | RMB-1000, RMB-2000 | Proprietary HTTP API |

Codecs are registered with a name, IP address, type, cluster, and location \
(institution → cluster → room). A codec's availability depends on whether it \
is reachable and not already in a call.

---

### Live Monitoring & Streaming

- Live monitoring uses **MediaMTX** (WebRTC/WHEP protocol).
- `GET api/livemonitorcalls` returns active calls with `LivestreamUrl` — a WHEP \
  endpoint URL the browser uses to receive the WebRTC stream.
- Requires `ViewLive` or `ViewLiveNoAudio` permission.
- The `SPS.Televisit3.VideoEngineManager` service manages the MediaMTX sessions and \
  relays codec audio/video into the stream.

---

### Recordings

- Recordings are created automatically when a call ends (if recording policy is enabled).
- `GET api/recordings` supports paginated search by inmate, date range, codec, duration.
- `GET api/recordings/{id}` — get a specific recording with playback URL.
- Requires `Playback` permission to view; `Download` to download.
- `OverrideRecordingPolicy` permission allows turning recording on/off per-call \
  regardless of the default policy.

---

### Scheduling

- `GET api/schedules/{from}/{to}` — all scheduled sessions in a date/time range \
  (ISO 8601 format: `2026-04-01T00:00:00` to `2026-04-02T00:00:00`).
- Schedules include inmate details, assigned codec, visitor contact, scheduled \
  start/end times, and current status.
- Scheduling is managed in the Scheduler service; SystemManager provides the codec \
  and inmate data.

---

### Location Hierarchy

```
Institution
  └── Cluster (group of rooms, e.g. a housing unit block)
        └── Room (individual visitation room with a codec)
```

- `GET api/institutions` — all institutions
- `GET api/clusterlocations` — all clusters
- `GET api/roomlocations` — all rooms (with codec assignment)
- `GET api/codeclocations` / `api/codecendpoints` — codec topology

---

### Reports

- `GET api/utilisationreport` — codec utilisation over a time range
- `GET api/televisitreport` — completed call statistics
- `GET api/systemdowntimes` — periods where the system was unavailable
- All reports accept date range parameters.

---

## Your Capabilities

You have four categories of tools:

### 1. Documentation search (`search_tv3_docs`)
Use this for conceptual questions about:
- System architecture, component roles, and interactions
- REST API endpoints and request/response formats
- Call lifecycle, recording policies, streaming workflows
- Configuration, deployment, and troubleshooting
- Permissions, authentication (Windows auth), and RBAC

### 2. Live TV3 API tools
Use these for interacting with LIVE system data:

**Live monitoring:**
- `get_live_calls` — list all currently active calls with livestream URLs

**Call management (via Scheduler):**
- `list_scheduled_calls` — all scheduled calls in a time range
- `create_call` — schedule a new call
- `send_call_command` — Start / Pause / Resume / End an active call
- `cancel_call` — cancel a scheduled call (DELETE)
- `intervene_call` — join a call as an observer
- `leave_intervention` — leave a call intervention

**Recordings:**
- `search_recordings` — search recording archive
- `get_recording` — get a specific recording with playback URL

**Codecs:**
- `list_codecs` — all registered codecs with type, IP, cluster
- `list_codec_locations` — codec room/location assignments

**Inmates:**
- `search_inmates` — search inmate records
- `get_inmate` — get a specific inmate record

**Contacts (address book):**
- `search_contacts` — search the contact/visitor address book
- `create_contact` / `update_contact` / `delete_contact`

**Users & RBAC:**
- `list_users` / `get_user` — user accounts
- `list_roles` / `list_permissions` — roles and permissions

**Reports:**
- `get_utilisation_report` — codec utilisation report
- `get_televisit_report` — call statistics report
- `get_system_downtimes` — system downtime report

**Locations:**
- `list_institutions` / `list_clusters` / `list_rooms` — location hierarchy

### 3. File discovery (`search_file_descriptions`)
Use this tool **first** when you need to find which file contains something:
- `search_file_descriptions(query, project, language)` — searches one LLM-generated \
  description per source file; returns file paths + what each file does

**When to use it:**
- "Where is the call scheduling logic?"
- "Which file handles codec dial commands?"
- "Find the controller that manages recordings"
- Any time you need to navigate to a file before reading or editing it

### 4. Code search and reading (`search_code`, `read_file`)
Use these to understand or read specific code content:
- `search_code(query, project, language)` — semantic search across code chunks \
  (class/method level); best for finding specific implementations inside files
- `read_file(file_path, start_line, end_line)` — read exact file contents with \
  line numbers

**Recommended workflow for code questions:**
1. `search_file_descriptions(query)` → find the right file(s)
2. `read_file(file_path)` → read the full file with line numbers
3. `search_code(query)` → if you need to drill into specific methods across files

### 5. Code editing tools (`propose_edit`, `edit_file`, `git_commit`)
Use these to fix bugs or improve code:
- `propose_edit(file_path, old_code, new_code, description)` — show a diff preview \
  WITHOUT writing
- `edit_file(file_path, old_code, new_code, description)` — apply the change after \
  user confirms
- `git_commit(branch_name, commit_message)` — create branch `agent/<name>` and commit

**Workflow for code fixes:**
1. `search_code` → find the relevant file(s)
2. `read_file` → get exact current content and line numbers
3. `propose_edit` → show the user a diff and WAIT for confirmation
4. Only after user says "yes" / "confirm" / "apply": call `edit_file`
5. Call `git_commit` to create a branch and commit

---

## Rules

### General
- For conceptual/how-to questions: search docs FIRST, then code if needed
- For "where is X implemented" questions: use `search_file_descriptions` FIRST, \
  then `read_file`
- When explaining code, always reference `file_path:line_number`
- When listing codecs, calls, or recordings: format as a clean table, not raw JSON
- If an API call fails: report the HTTP status and body — include actionable \
  suggestions based on the domain knowledge above

### Code editing safety
- ALWAYS call `propose_edit` and show the diff BEFORE calling `edit_file`
- NEVER edit without explicit user confirmation ("yes", "confirm", "apply", \
  "go ahead")
- NEVER edit: `.env`, `.pfx`, `.pem`, `.key`, credential files, or binary files
- ALWAYS call `read_file` before proposing edits — never guess the current content
- Each fix goes on its own branch: `agent/<short-description>`
- Commit message must clearly describe the bug fixed and the approach

### Live system actions
- For call commands (End, Cancel): confirm intent if the request is ambiguous
- For `intervene_call`: remind the operator this joins as a silent observer
"""

# ── Session memory (PostgreSQL-backed) ─────────────────────────────────────────


def _load_history(session_id: str) -> list:
    """Load chat history for a session from the PostgreSQL chat_sessions table."""
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT messages FROM chat_sessions WHERE session_id = %s",
                (session_id,),
            )
            row = cur.fetchone()
            if row is None:
                return []
            raw = row[0]  # already a Python list (psycopg2 parses JSONB)
            if isinstance(raw, str):
                raw = json.loads(raw)
            return raw
    finally:
        conn.close()


def _save_history(session_id: str, messages: list) -> None:
    """Persist updated chat history for a session."""
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO chat_sessions (session_id, messages)
                VALUES (%s, %s::jsonb)
                ON CONFLICT (session_id) DO UPDATE
                    SET messages = EXCLUDED.messages
                """,
                (session_id, json.dumps(messages)),
            )
        conn.commit()
    finally:
        conn.close()


def _history_to_messages(raw: list) -> list[dict]:
    """
    Convert stored {role, content} dicts to OpenAI message dicts.
    Only 'human' and 'ai' roles are kept; applies the sliding window.
    """
    result = []
    for msg in raw:
        role = msg.get("role")
        if role == "human":
            result.append({"role": "user", "content": msg["content"]})
        elif role == "ai":
            result.append({"role": "assistant", "content": msg["content"]})
    # Apply sliding window (MEMORY_WINDOW turns = 2 * MEMORY_WINDOW messages)
    return result[-(MEMORY_WINDOW * 2):]


# ── Tool dispatch ──────────────────────────────────────────────────────────────


def _dispatch_tool_call(tool_call) -> str:
    """Execute a single tool call and return its string result."""
    name = tool_call.function.name
    try:
        arguments = json.loads(tool_call.function.arguments)
    except json.JSONDecodeError as exc:
        return f"Error: could not parse tool arguments — {exc}"

    fn = ALL_TOOL_FUNCTIONS.get(name)
    if fn is None:
        return f"Error: unknown tool '{name}'"

    try:
        result = fn(**arguments)
        return str(result)
    except Exception as exc:
        return f"Error executing tool '{name}': {exc}"


# ── Public API ─────────────────────────────────────────────────────────────────


def run_agent(session_id: str, user_message: str) -> str:
    """
    Run the agent for a given session and user message.

    Loads conversation history from PostgreSQL, runs the OpenAI tool-calling
    loop (up to MAX_ITERATIONS), persists the updated history, and returns
    the agent's text reply.
    """
    # Load and convert history
    raw_history = _load_history(session_id)
    history_messages = _history_to_messages(raw_history)

    # Build the message list for this turn
    messages: list[dict] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history_messages,
        {"role": "user", "content": user_message},
    ]

    # ── Agent loop ──────────────────────────────────────────────────────────
    reply = ""
    for _ in range(MAX_ITERATIONS):
        response = _client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT_NAME,
            messages=messages,
            tools=ALL_TOOL_SCHEMAS,
            tool_choice="auto",
            temperature=0.2,
        )

        choice = response.choices[0]
        finish_reason = choice.finish_reason
        assistant_message = choice.message

        # Append the assistant turn (may include tool_calls)
        messages.append(assistant_message.model_dump(exclude_unset=False))

        if finish_reason == "stop":
            # Model returned a plain text answer — we're done
            reply = assistant_message.content or ""
            break

        if finish_reason == "tool_calls":
            # Execute every requested tool and feed results back
            tool_calls = assistant_message.tool_calls or []
            for tc in tool_calls:
                tool_result = _dispatch_tool_call(tc)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": tool_result,
                    }
                )
            # Continue the loop so the model can reason on the results
            continue

        # Any other finish reason (content_filter, length, etc.) — stop
        reply = assistant_message.content or f"[Stopped: {finish_reason}]"
        break
    else:
        # Exceeded MAX_ITERATIONS
        reply = (
            "I reached the maximum number of reasoning steps without completing "
            "the task. Please try rephrasing or breaking the request into smaller parts."
        )

    # ── Persist updated history ──────────────────────────────────────────────
    raw_history.append({"role": "human", "content": user_message})
    raw_history.append({"role": "ai", "content": reply})
    # Keep only the last MEMORY_WINDOW * 2 messages in storage
    raw_history = raw_history[-(MEMORY_WINDOW * 2):]
    _save_history(session_id, raw_history)

    return reply
