# TeleVisit 3 — System Architecture

## Overview

TeleVisit 3 (TV3) is a correctional facility inmate video visitation platform. It manages scheduled video calls between inmates and visitors, with live operator monitoring, recording playback, administrative user management, and reporting.

The system is a distributed, multi-service architecture composed of:

- A legacy **.NET Framework** REST API backend (primary business logic)
- A modern **Next.js 15** frontend (TypeScript)
- A **.NET 8** background service (VideoEngineManager)
- A **Java** recording service and streaming proxy
- A **Redis** publish/subscribe message bus
- **MediaMTX** for WebRTC live video streaming
- **SQL Server** as the primary database
- **Pexip** for VMR (Virtual Meeting Room) conferencing

---

## High-Level Component Map

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         Browser / Operator Client                        │
│                     Next.js 15 Frontend (Port 3000)                      │
└──────────────┬───────────────────────────────────────┬───────────────────┘
               │ HTTPS REST                            │ WebRTC / WHEP
               ▼                                       ▼
┌─────────────────────────────┐         ┌──────────────────────────────────┐
│  GW.Televisit.SystemManager │         │       MediaMTX Server            │
│  ASP.NET Web API (IIS)      │         │  (Port 18889 — Live Streams)     │
│  Primary REST Backend       │         └──────────────────────────────────┘
└──────┬──────────────────────┘                        ▲
       │ Entity Framework                              │ REST (path CRUD)
       ▼                                               │
┌─────────────────────────────┐         ┌──────────────────────────────────┐
│       SQL Server DB         │         │  SPS.Televisit3.VideoEngineManager│
│  (TB_Calls, TB_Schedules,   │◄────────│  .NET 8 Background Service       │
│   TB_Users, TB_Recordings…) │         │  Manages MediaMTX path per call  │
└─────────────────────────────┘         └──────────────────────────────────┘
       │
       │ Redis Pub/Sub
       ▼
┌─────────────────────────────┐         ┌──────────────────────────────────┐
│  GW.Televisit.Scheduler     │         │  GW.Televisit.SystemMonitor      │
│  ASP.NET Web API + SignalR  │         │  ASP.NET Web API                 │
│  Call lifecycle mgmt        │         │  Codec/node health monitor       │
└──────┬──────────────────────┘         └──────────────┬───────────────────┘
       │                                               │
       ▼                                               ▼
┌──────────────────────────────────────────────────────────────────────────┐
│            Codec Hardware Layer (ICodec abstraction)                     │
│       Cisco SX / MX Series · Cisco RoomOS · RMB Codecs                  │
└──────────────────────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────┐         ┌──────────────────────────────────┐
│       Pexip VMR              │         │  Door Controllers                │
│  (Conferencing bridge)      │         │  (Facility door control)         │
└─────────────────────────────┘         └──────────────────────────────────┘
```

---

## Services and Responsibilities

### 1. `GW.Televisit.SystemManager` — Primary REST API
- **Technology**: ASP.NET Web API (.NET Framework 4.x), hosted on IIS
- **Responsibility**: All business logic REST endpoints for calls, schedules, users, roles, permissions, codecs, recordings, reports, and configuration.
- **Auth**: Custom OAuth 2.0 server (`/token` endpoint), issues JWT Bearer tokens.
- **Database**: SQL Server via Entity Framework (Code First, `GW.Televisit.Models`).
- **Port**: 5600 (configurable via `BACKEND_API_URL`)

### 2. `sps.televisit3.web` — Frontend
- **Technology**: Next.js 15 (App Router), TypeScript 5, Tailwind CSS v4
- **Responsibility**: Operator UI — live monitoring, playback, user management, role/permission management, reports.
- **Auth**: NextAuth.js v4 (Credentials provider), JWT session.
- **Port**: 3000 (PM2, standalone build)
- **Communication**: Proxies API calls through its own Next.js API routes to the backend.

### 3. `GW.Televisit.Scheduler` — Session Scheduler
- **Technology**: ASP.NET Web API + SignalR (.NET Framework)
- **Responsibility**: Active call lifecycle — creating/closing calls, managing participants and endpoints, sending codec commands (dial, hangup), door control, intercom/intervene.
- **Instances**: Multiple instances (A–F) for load distribution, each with its own launch script.
- **Messaging**: Redis pub/sub for event coordination.

### 4. `GW.Televisit.SystemMonitor` — System Monitor
- **Technology**: ASP.NET Web API (.NET Framework)
- **Responsibility**: Monitors Pexip conference nodes and codec hardware in real time. Detects call state changes, manages conference creation/teardown, coordinates with codec layer.

### 5. `SPS.Televisit3.VideoEngineManager` — Video Engine Manager
- **Technology**: .NET 8 `BackgroundService` (Windows Service)
- **Responsibility**: Watches SQL Server change tracking or polls the live calls API. For each active call, dynamically creates/removes a path in the MediaMTX streaming server via its REST API. Ensures a live WebRTC stream path exists for every active call.

### 6. `GW.Televisit.Recorder` (Java) — Recording Service
- **Technology**: Java
- **Responsibility**: Captures and stores call recordings.

### 7. `GW.Televisit.StreamingProxy` (Java) — Streaming Proxy
- **Technology**: Java
- **Responsibility**: Proxies video streams between codec hardware and MediaMTX or other stream consumers.

### 8. `GW.MessageBus.*` — Message Bus
- **Technology**: Redis pub/sub, StackExchange.Redis, Rx.NET (Reactive Extensions)
- **Responsibility**: Event-driven coordination between Scheduler, SystemMonitor, and other services. Patterns include fire-and-forget commands and request/response messages.

---

## Data Flow: Scheduling a Video Visit

```
1. Operator creates a schedule via UI
   → POST /api/schedules  (Next.js API route)
   → POST /schedules      (SystemManager backend)
   → Inserts TB_Schedules, TB_Schedule_Participants

2. Scheduled time arrives → Scheduler service activates the call
   → Creates TB_Calls record
   → Sends dial commands to codec hardware via ICodec
   → Creates Pexip VMR conference
   → Publishes "call started" event on Redis

3. SystemMonitor receives event
   → Confirms conference nodes are healthy
   → Updates codec status

4. VideoEngineManager detects new active call (via change tracking or poll)
   → Calls MediaMTX REST API → creates streaming path /{callId}

5. Operator opens Live Monitoring page
   → Frontend polls GET /api/calls/live every 10 seconds
   → Clicks call row → WebRTCPlayer connects to MediaMTX WHEP endpoint
   → Live stream displays in browser

6. Call ends → Scheduler teardown
   → Updates TB_Calls (end time, status)
   → Sends hangup command to codecs
   → Deletes Pexip conference
   → VideoEngineManager removes MediaMTX path
   → Recorder stores recording reference in TB_Recordings
```

---

## Deployment Model

| Component | Host | Process Manager |
|---|---|---|
| `sps.televisit3.web` | Any Node-capable server | PM2 (port 3000) |
| `GW.Televisit.SystemManager` | Windows Server + IIS | IIS Application Pool |
| `GW.Televisit.Scheduler` | Windows Server | .bat scripts (instances A–F) |
| `GW.Televisit.SystemMonitor` | Windows Server | IIS / Windows Service |
| `SPS.Televisit3.VideoEngineManager` | Windows Server | Windows Service (.NET 8) |
| `GW.Televisit.Recorder` | Server | Java process |
| MediaMTX | Any server | Native process / service |
| SQL Server | Windows Server | SQL Server service |
| Redis | Any server | Redis service |
| Pexip | Pexip infrastructure | Pexip managed |

---

## Network Configuration (Reference)

From `.env.development`:

| Variable | Value | Purpose |
|---|---|---|
| `BACKEND_API_URL` | `http://11.1.2.81:5600` | SystemManager REST API |
| `NEXT_PUBLIC_STREAM_BASE_URL` | `http://11.1.2.84:18889` | MediaMTX WHEP stream base |
| `NEXTAUTH_URL` | `http://localhost:3000` | NextAuth.js callback URL |

---

## Solution Structure

The Visual Studio solution `GW.Televisit3.sln` (in `src/`) contains 30+ C# projects. Key groupings:

| Group | Projects |
|---|---|
| Core API | `GW.Televisit.SystemManager`, `GW.Televisit.Api`, `GW.Televisit.Api.*` |
| Models & Infrastructure | `GW.Televisit.Models`, `GW.Televisit.Core`, `GW.Televisit.Infrastructure` |
| Codecs | `GW.Televisit.Codecs`, `.Codecs.SX`, `.Codecs.MX`, `.Codecs.RMB` |
| Hardware Libs | `Nete2.DeviceLib`, `Nete2.MXLib`, `Nete2.TCLib`, `Nete2.RoomOSLib` |
| Services | `GW.Televisit.Scheduler`, `GW.Televisit.SystemMonitor` |
| Modern (.NET 8) | `SPS.Televisit3.VideoEngineManager` |
| Frontend | `sps.televisit3.web` (npm project, outside .sln) |
| Tests | `GW.Televisit.Tests`, `GW.Televisit.Api.Tests`, `GW.Televisit.LoatTest2` |
