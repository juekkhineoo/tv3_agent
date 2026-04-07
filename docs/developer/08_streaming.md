# TeleVisit 3 — Live Streaming Infrastructure

## Overview

TeleVisit 3 delivers live video streams of active calls to operators via WebRTC. The pipeline runs from codec hardware → Java streaming proxy → **MediaMTX** server → browser (WebRTC/WHEP).

---

## Components

```
Codec Hardware  ──→  Java Streaming Proxy  ──→  MediaMTX Server  ──→  Browser (WebRTC)
(Cisco SX/MX)        (RTSP/relay)               (Port 18889)          (WHEP pull)
                                                       ▲
                                               VideoEngineManager
                                               (manages path config)
```

---

## MediaMTX

**MediaMTX** is an open-source media server that supports RTSP, RTMP, HLS, WebRTC (WHEP/WHIP), and SRT protocols.

In TeleVisit 3:
- Each active call has a **named path** in MediaMTX: `/{callId}`
- The Java streaming proxy pushes video into that path
- The browser pulls the stream using WHEP from: `{STREAM_BASE_URL}/{callId}/whep`

### MediaMTX REST API

MediaMTX exposes a REST API on port 9997 (default). The VideoEngineManager uses this to dynamically manage paths.

**Create a path:**
```http
POST http://mediamtx-host:9997/v3/config/paths/add/{callId}
Content-Type: application/json

{
  "source": "rtsp://...",
  "sourceOnDemand": true
}
```

**Delete a path:**
```http
DELETE http://mediamtx-host:9997/v3/config/paths/remove/{callId}
```

---

## VideoEngineManager — Path Lifecycle

The `SPS.Televisit3.VideoEngineManager` service keeps MediaMTX in sync with the active calls database.

### Detection Methods

**Option 1: SQL Server Change Tracking** (preferred, `"UseChangeTracking": true`)
- Queries `CHANGETABLE(CHANGES TB_Calls, @lastVersion)` for efficient delta detection
- On startup, syncs all currently-active calls
- On change detection, adds or removes MediaMTX paths accordingly

**Option 2: Polling** (`"UseChangeTracking": false`)
- Calls `GET {ApiSettings.BaseUrl}/api/livemonitorcalls` every `PollingSettings.IntervalMs` ms
- Computes diff against previously known active calls
- Adds/removes MediaMTX paths for the diff

### Configuration (`appsettings.json`)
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
    "ConnectionString": "Server=...;Database=TeleVisitDb;..."
  },
  "PollingSettings": {
    "IntervalMs": 5000
  },
  "UseChangeTracking": true
}
```

---

## WHEP (WebRTC HTTP Egress Protocol)

WHEP is a standardized protocol for pulling WebRTC streams over HTTP. It is supported natively by MediaMTX and modern browsers.

### Flow
1. Browser sends `POST /{callId}/whep` to MediaMTX with SDP offer
2. MediaMTX responds with SDP answer
3. Browser establishes WebRTC peer connection
4. Live video/audio stream begins

### Frontend WHEP URL
```
{NEXT_PUBLIC_STREAM_BASE_URL}/{callId}/whep
```

Example: `http://11.1.2.84:18889/abc123/whep`

---

## WebRTCPlayer Component

Located at `src/sps.televisit3.web/components/monitoring/WebRTCPlayer.tsx`.

### Features
- Connects to MediaMTX WHEP endpoint using the `callId` as path
- Displays inside a `Dialog` modal on the Live Monitoring page
- Automatic retry logic:
  - On **404** (path not yet created by VideoEngineManager): retries up to `NEXT_PUBLIC_WEBRTC_MAX_404_RETRIES` times (default: 3) with `NEXT_PUBLIC_WEBRTC_RETRY_DELAY_MS` delay (default: 2000 ms)
  - On **other errors** (network interruption): retries indefinitely with delay
- Stops retrying when the Dialog is closed

### Environment Variables
```
NEXT_PUBLIC_STREAM_BASE_URL=http://11.1.2.84:18889
NEXT_PUBLIC_WEBRTC_MAX_404_RETRIES=3
NEXT_PUBLIC_WEBRTC_RETRY_DELAY_MS=2000
```

---

## Java Components

### `GW.Televisit.StreamingProxy`
- Java-based service
- Receives video from codec hardware (typically RTSP)
- Relays/re-encodes and pushes into MediaMTX paths
- Handles protocol translation between codec output and MediaMTX input

### `GW.Televisit.Recorder`
- Java-based service
- Subscribes to active call streams
- Records call video/audio to disk
- On completion, the file reference is stored in `TB_Recordings`

---

## Ports Reference

| Service | Port | Protocol |
|---|---|---|
| MediaMTX WHEP/API (stream) | 18889 | HTTP/WebRTC |
| MediaMTX REST management | 9997 | HTTP |
| Java streaming proxy | varies | RTSP / internal |
| Codec hardware | 80/443/5060 | HTTP / SIP |

---

## Troubleshooting Streams

### Stream shows "Not Found" / 404 in player
- VideoEngineManager has not yet created the MediaMTX path
- Verify VideoEngineManager is running and healthy
- Check VideoEngineManager logs for errors connecting to MediaMTX REST API
- Check `UseChangeTracking` setting — ensure SQL Server Change Tracking is enabled on `TB_Calls` if `UseChangeTracking: true`

### Stream loads but shows black video
- Java streaming proxy may not be pushing data to MediaMTX
- Check proxy logs for connection errors to codec hardware
- Verify codec hardware is actively streaming

### WebRTC fails to connect in browser
- Check CORS settings on MediaMTX configuration
- Verify `NEXT_PUBLIC_STREAM_BASE_URL` points to the correct MediaMTX host/port
- Browser requires HTTPS or localhost for WebRTC API; ensure network config is correct

### Path exists in MediaMTX but no video
- Verify the call is truly active in `TB_Calls` (non-null `StartTime`, null `EndTime`)
- Confirm Java streaming proxy is operational and pushing the stream
