# TeleVisit 3 — Background Services

## Services Overview

| Service | Technology | Role |
|---|---|---|
| `GW.Televisit.Scheduler` | ASP.NET Web API + SignalR (.NET Framework) | Active call lifecycle manager |
| `GW.Televisit.SystemMonitor` | ASP.NET Web API (.NET Framework) | Hardware and conference node monitor |
| `SPS.Televisit3.VideoEngineManager` | .NET 8 BackgroundService | MediaMTX streaming path manager |
| `GW.Televisit.Recorder` | Java | Call recording service |
| `GW.Televisit.StreamingProxy` | Java | Video stream relay |

---

## GW.Televisit.Scheduler

### Location
`src/GW.Televisit.Scheduler/`

### Purpose
The Scheduler manages the complete **active call lifecycle**:
1. Receives schedule activation triggers (from the database or time-based triggers)
2. Creates call records in `TB_Calls`
3. Dials codec hardware using `ICodec.Dial()`
4. Creates Pexip VMR if conferencing is needed
5. Opens facility doors via door controller APIs
6. Manages call participants
7. Tears down calls: hangup codecs, close VMR, update DB, close doors
8. Handles intercom and intervene commands

### Instances
The Scheduler is designed to run as multiple instances (A–F) for load distribution across different facility areas. Each instance has a dedicated `.bat` launch script:
- `StartSchedulerA.bat`, `StartSchedulerB.bat`, etc.
- Each instance handles a subset of rooms/codecs

### SignalR Hubs
The Scheduler exposes SignalR hubs for real-time event push to connected clients (status updates, call state changes).

### Key Controllers

| Controller | Responsibilities |
|---|---|
| `CallsController` | Create, update, and delete active calls |
| `SchedulesController` | Manage schedule entries |
| `ParticipantsController` | Manage call participants |
| `CodecCommandsController` | Forward codec control commands |
| `DoorCommandsController` | Open/close facility doors |
| `IntercomController` | Intercom/intervene during active calls |
| `ClientConfigController` | Serve client configuration |

### Redis Messaging
The Scheduler subscribes to and publishes events on Redis channels using `GW.Televisit.Redis.RedisMessageBus`:
- Publishes: `call.started`, `call.ended`, `participant.joined`, `participant.left`
- Subscribes to: codec status changes from SystemMonitor

---

## GW.Televisit.SystemMonitor

### Location
`src/GW.Televisit.SystemMonitor/`

### Purpose
SystemMonitor runs continuous health monitoring:
1. Polls each registered codec for its current status
2. Updates `TB_Codecs.Status` in the database
3. Monitors Pexip conference node health
4. Detects call state changes at the conference level (participant join/leave events from Pexip)
5. Publishes codec status change events to Redis
6. Coordinates with Scheduler when hardware anomalies occur during active calls

### Key Monitoring Activities
- **Codec polling**: Connects to each `ICodec` instance, reads status, writes to DB
- **Pexip event subscription**: Listens for Pexip webhook callbacks on participant/conference events
- **Alert handling**: Detects conditions like "codec went offline during call" and notifies operators

---

## SPS.Televisit3.VideoEngineManager

### Location
`src/SPS.Televisit3.VideoEngineManager/`

### Technology
- .NET 8 `BackgroundService`
- Deployable as a Windows Service (`sc create ...` or via installer)
- EF Core for SQL Server access

### Purpose
Keeps MediaMTX streaming server synchronized with active calls:
- Detects new active calls → creates MediaMTX streaming path
- Detects ended calls → removes MediaMTX streaming path

### Detection Modes

#### SQL Server Change Tracking (recommended)
```json
"UseChangeTracking": true
```
- Uses `CHANGETABLE(CHANGES TB_Calls, @lastVersion)` for efficient delta queries
- No full table scan; only changed rows are returned
- Low latency: detects new calls within the polling interval (`IntervalMs`)

#### Polling Mode
```json
"UseChangeTracking": false
```
- Calls `GET /api/livemonitorcalls` every `IntervalMs` milliseconds
- Computes set difference between current and previous call list
- Simpler but less efficient for large call volumes

### Startup Behavior
Regardless of mode, on startup the service:
1. Fetches all currently active calls
2. Fetches all currently configured MediaMTX paths
3. Creates any paths that are missing
4. Removes any paths for calls that are no longer active (cleanup from previous crash)

### Configuration
```json
{
  "ApiSettings": {
    "BaseUrl": "http://11.1.2.81:5600",
    "JwtToken": "eyJ..."
  },
  "MediaMtxSettings": {
    "BaseUrl": "http://11.1.2.84:9997"
  },
  "DatabaseSettings": {
    "ConnectionString": "Server=...;Database=TeleVisitDb;Integrated Security=true;"
  },
  "PollingSettings": {
    "IntervalMs": 5000
  },
  "UseChangeTracking": true
}
```

### Installing as Windows Service
```powershell
sc.exe create "TV3-VideoEngineManager" `
  binpath= "C:\Services\VideoEngineManager\SPS.Televisit3.VideoEngineManager.exe" `
  start= auto

sc.exe start "TV3-VideoEngineManager"
```

---

## GW.Televisit.Recorder (Java)

### Location
`java/GW.Televisit.Recorder/`

### Purpose
Records active call video/audio streams:
- Subscribes to active MediaMTX paths
- Captures to disk in the configured recording format
- On completion, creates a `TB_Recordings` record with file path, duration, and call reference

---

## GW.Televisit.StreamingProxy (Java)

### Location
`java/GW.Televisit.StreamingProxy/`

### Purpose
Acts as a bridge between codec hardware and MediaMTX:
- Receives codec video output (typically RTSP/H.264)
- Re-encodes or relays to MediaMTX input path
- Handles protocol conversion (e.g., Cisco xAPI stream → RTSP → MediaMTX RTSP input)

---

## Redis Message Bus (`GW.MessageBus.*`)

### Projects
- `GW.MessageBus.Core` — interfaces and message types
- `GW.MessageBus.Client` — consumer/subscriber
- `GW.MessageBus.Service` — publisher/service

### Transport
`StackExchange.Redis` over Redis pub/sub channels.

### Reactive Streams
Uses **Rx.NET** (`System.Reactive`) to expose Redis channel subscriptions as `IObservable<T>` streams. Services can compose reactive pipelines over these streams.

### Example Usage (Scheduler publishing a call event)
```csharp
_messageBus.Publish("call.started", new CallStartedMessage
{
    CallId = callId,
    RoomId = roomId,
    StartTime = DateTime.UtcNow
});
```

### Example Usage (SystemMonitor subscribing)
```csharp
_messageBus.Subscribe<CallStartedMessage>("call.started")
    .Subscribe(msg => HandleCallStarted(msg));
```

---

## Logging

All .NET services use **NLog** for structured logging. Log files are typically written to a `logs/` directory relative to the service executable. Severity levels: `Trace`, `Debug`, `Info`, `Warn`, `Error`, `Fatal`.

Application Insights telemetry is configured in `GW.Televisit.SystemManager` for Azure-based monitoring.
