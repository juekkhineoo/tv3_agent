# TV3 Agent

A tool-calling LangChain agent for the **TeleVisit 3** correctional facility
video visitation platform.

The agent can answer questions about the TV3 system using vectorized
documentation and source code, interact with live TV3 API endpoints (calls,
codecs, recordings, inmates, contacts, reports), and read/edit/commit changes
to the TV3 source repository.

---

## Project structure

```
tv3_agent/
├── app/
│   ├── main.py          # FastAPI server: POST /chat, DELETE /chat/{id}, GET /health
│   ├── agent.py         # LangChain tool-calling agent + PostgreSQL session memory
│   ├── vectorstore.py   # pgvector search functions (docs, code, file descriptions)
│   └── tools/
│       ├── api_client.py    # Shared requests client (Windows NTLM auth)
│       ├── docs.py          # search_tv3_docs
│       ├── live_monitor.py  # get_live_calls
│       ├── calls.py         # list_scheduled_calls, create_call, send_call_command,
│       │                    #   cancel_call, intervene_call, leave_intervention
│       ├── recordings.py    # search_recordings, get_recording
│       ├── codecs.py        # list_codecs, list_codec_locations, list_institutions,
│       │                    #   list_clusters, list_rooms
│       ├── inmates.py       # search_inmates, get_inmate
│       ├── contacts.py      # search_contacts, get_contact, create_contact,
│       │                    #   update_contact, delete_contact
│       ├── users.py         # list_users, get_user, list_roles, list_permissions
│       ├── reports.py       # get_utilisation_report, get_televisit_report,
│       │                    #   get_system_downtimes
│       ├── file_search.py   # search_file_descriptions
│       ├── code_search.py   # search_code
│       └── code_edit.py     # read_file, propose_edit, edit_file, git_commit
├── scripts/
│   ├── setup.sql                    # pgvector schema (run once)
│   ├── ingest_docs.py               # embed TV3 docs → documents table
│   ├── ingest_code.py               # embed TV3 source → code_chunks table
│   └── ingest_file_descriptions.py  # generate + embed file summaries
├── static/
│   └── index.html        # TV3-branded dark-theme chat UI
├── docs/
│   ├── developer/        # 11 markdown files (architecture, API, auth, streaming, …)
│   └── operator/         # 7 markdown files (UI guides, reports, troubleshooting, …)
├── docker-compose.yml    # pgvector/pgvector:pg16 container
├── requirements.txt
├── .env.example
└── README.md
```

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.11+ | |
| Docker (or PostgreSQL 14+ with pgvector) | For the vector database |
| Azure OpenAI | GPT-4o + text-embedding-ada-002 deployments required |
| TV3 system access | NTLM credentials or on-domain process for live API tools |

---

## Quick start

### 1. Install dependencies

```bash
cd tv3_agent
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS

pip install -r requirements.txt
```

### 2. Configure environment

```bash
copy .env.example .env
# Edit .env — fill in Azure OpenAI credentials, DATABASE_URL, TV3 API URLs
```

### 3. Start the database

```bash
docker compose up -d
# Waits for health check, then schema is auto-applied from scripts/setup.sql
```

### 4. Ingest documentation

```bash
python scripts/ingest_docs.py
```

### 5. Ingest source code (optional — enables code search tools)

```bash
# Ingest all projects
python scripts/ingest_code.py

# Ingest a single project
python scripts/ingest_code.py --project GW.Televisit.SystemManager

# Generate file descriptions (for search_file_descriptions tool)
python scripts/ingest_file_descriptions.py
```

### 6. Start the agent server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The chat UI is at `http://localhost:8000`.
API docs at `http://localhost:8000/docs`.

---

## API reference

### `POST /chat`

Send a message to the agent.

```json
{
  "message": "Show me all live calls",
  "session_id": ""
}
```

Returns:

```json
{
  "reply": "Here are the currently active calls: …",
  "session_id": "a1b2c3d4-…"
}
```

Pass the returned `session_id` in follow-up messages to maintain conversation context.

### `DELETE /chat/{session_id}`

Clear the conversation history for a session.

### `GET /health`

Returns PostgreSQL connectivity status.

---

## Configuration reference

| Variable | Default | Description |
|---|---|---|
| `AZURE_OPENAI_ENDPOINT` | — | **Required.** Azure OpenAI resource endpoint |
| `AZURE_OPENAI_API_KEY` | — | **Required.** Azure OpenAI API key |
| `AZURE_OPENAI_API_VERSION` | — | **Required.** e.g. `2024-10-01-preview` |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | — | **Required.** Chat model deployment (e.g. `gpt-4o`) |
| `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` | `text-embedding-ada-002` | Embedding deployment |
| `DATABASE_URL` | — | **Required.** PostgreSQL connection string |
| `TV3_API_URL` | `http://localhost` | SystemManager base URL |
| `TV3_SCHEDULER_URL` | `http://localhost:5001` | Scheduler base URL |
| `TV3_API_USER` | — | Windows domain user for NTLM auth |
| `TV3_API_PASSWORD` | — | Windows password (or leave empty for current identity) |
| `MEMORY_WINDOW` | `20` | Number of conversation turns to retain |
| `RAG_TOP_K` | `5` | Doc chunks retrieved per query |
| `CODE_TOP_K` | `6` | Code chunks retrieved per query |
| `FILE_DESC_TOP_K` | `10` | File descriptions retrieved per query |

---

## Architecture

```
Browser / curl
    │
    ▼  POST /chat
FastAPI (app/main.py)
    │
    ▼
LangChain AgentExecutor (app/agent.py)
  - AzureChatOpenAI (GPT-4o)
  - create_openai_functions_agent
  - Per-session memory in PostgreSQL chat_sessions
    │
    ├─ search_tv3_docs          → pgvector documents table
    ├─ search_code              → pgvector code_chunks table
    ├─ search_file_descriptions → pgvector file_descriptions table
    ├─ read_file / propose_edit / edit_file / git_commit  → TV3 repo on disk
    ├─ get_live_calls           → GET api/livemonitorcalls (SystemManager)
    ├─ list_scheduled_calls     → GET api/schedules/{from}/{to} (Scheduler)
    ├─ send_call_command        → POST api/callcommands (SystemManager)
    ├─ cancel_call              → DELETE api/calls/{id} (Scheduler)
    ├─ search_recordings        → GET api/recordings (SystemManager)
    ├─ list_codecs              → GET api/codecs (SystemManager)
    ├─ search_inmates           → GET api/inmates (SystemManager)
    ├─ search_contacts          → GET api/contacts/search (SystemManager)
    ├─ list_users / list_roles  → GET api/users, api/roles (SystemManager)
    └─ get_utilisation_report … → GET api/utilisationreport … (SystemManager)
```
