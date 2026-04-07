# TeleVisit 3 — Codec Hardware Integration

## Overview

TeleVisit 3 controls physical video codec hardware (Cisco SX, MX, RoomOS, and RMB devices) through a unified `ICodec` abstraction. The Scheduler service uses this interface to dial, hang up, send commands, and monitor hardware state without knowing the specific codec model.

---

## ICodec Interface

Defined in `GW.Televisit.Codecs/ICodec.cs`.

### Properties

| Property | Type | Description |
|---|---|---|
| `Name` | string | Codec device name |
| `IsConnected` | bool | Whether the codec is currently connected |
| `Volume` | int | Current audio volume level |
| `IsInCall` | bool | Whether the codec is in an active call |
| `IsMuted` | bool | Whether the microphone is muted |
| `Status` | string | Current codec status string |

### Events

| Event | Trigger |
|---|---|
| `OnConnected` | Codec connection established |
| `OnDisconnected` | Codec connection lost |
| `OnCallStarted` | A call began on this codec |
| `OnCallEnded` | A call ended on this codec |
| `OnStatusChanged` | Codec status changed |
| `OnError` | An error occurred |

### Methods

| Method | Description |
|---|---|
| `Connect()` | Establish connection to codec |
| `Disconnect()` | Close connection |
| `Dial(address)` | Dial an address (SIP/H.323) |
| `Hangup()` | Hang up the current call |
| `SetVolume(level)` | Set audio output volume |
| `MuteMic()` | Mute microphone |
| `UnmuteMic()` | Unmute microphone |
| `PanCamera(direction, speed)` | Pan camera left/right |
| `TiltCamera(direction, speed)` | Tilt camera up/down |
| `ZoomCamera(direction, speed)` | Zoom camera in/out |
| `SetCameraPreset(presetId)` | Move to a saved camera position |
| `SaveCameraPreset(presetId)` | Save current position as preset |
| `DisplayMessage(message)` | Show text on the codec screen |
| `ClearMessage()` | Clear displayed message |
| `StartPresentation()` | Start sending presentation |
| `StopPresentation()` | Stop presentation |
| `StartRecording()` | Start on-device recording |
| `StopRecording()` | Stop on-device recording |
| `Standby()` | Put codec in standby mode |
| `WakeUp()` | Wake codec from standby |

---

## Codec Drivers

### Cisco SX Series (`GW.Televisit.Codecs.SX`)
- Targets Cisco SX10, SX20, SX80
- Communicates via Cisco's xAPI (Telnet/SSH)
- Uses `Nete2.TCLib` or `Nete2.DeviceLib` for low-level transport

### Cisco MX Series (`GW.Televisit.Codecs.MX`)
- Targets Cisco MX200, MX300, MX700, MX800
- Uses xAPI over Telnet/SSH
- Uses `Nete2.MXLib`

### Cisco RoomOS (`Nete2.RoomOSLib`)
- Targets newer Cisco Room Kit, Board, Desk, and Navigator series
- Communicates via HTTP/WebSocket xAPI
- Supports Cisco cloud-registered and on-premise devices

### RMB Codecs (`GW.Televisit.Codecs.RMB`)
- Targets RMB-branded correctional facility video systems
- Custom protocol implementation

---

## Codec Registration

Codecs are registered and managed via the backend API:

```
GET  /api/codecs              — list all codecs
POST /api/codecs              — register a new codec
PUT  /api/codecs/{id}         — update codec config (IP, model, location)
```

Codec data is stored in `TB_Codecs` with location data in `TB_Codec_Locations`.

---

## Codec Hardware Libraries (Nete2)

| Library | Purpose |
|---|---|
| `Nete2.DeviceLib` | Low-level device connection management |
| `Nete2.MXLib` | Cisco MX series protocol implementation |
| `Nete2.TCLib` | Cisco TC (SX series) protocol implementation |
| `Nete2.RoomOSLib` | Cisco RoomOS API implementation |
| `Nete2.Telepresence.Models` | Shared telepresence data models |

---

## Pexip Integration (`GW.Televisit.Api.Pexip`)

For calls involving a Pexip conferencing bridge (multi-party or remote visitor calls):

- `SystemMonitor` creates a **VMR (Virtual Meeting Room)** in Pexip when a call is activated
- Codec hardware is dialled into the Pexip VMR
- Remote visitor soft clients also join the same VMR
- `SystemMonitor` tears down the VMR when the call ends

### Pexip API Usage
- REST API calls to the Pexip management node
- VMR creation/deletion
- Participant management

---

## Door Controller Integration (`GW.Televisit.Api.Door`)

Door controllers are physical hardware that lock/unlock facility doors as part of the visitation workflow.

- Managed via `/api/doorcontrollers` endpoints
- Stored in `TB_Door_Controllers`
- The Scheduler service sends door open/close commands as part of call setup and teardown
- A `GW.Televisit.DoorCtrlSimulator` project provides a mock implementation for testing

---

## Adding a New Codec Driver

1. Create a new project `GW.Televisit.Codecs.<Model>`
2. Implement `ICodec` interface from `GW.Televisit.Codecs`
3. Register the driver in the `CodecFactory` (or dependency injection) in `GW.Televisit.Scheduler`
4. Add the model name to the `Model` column values in `TB_Codecs`
5. Test using `GW.Televisit.ClientSimulator` to simulate a codec participant

---

## Codec Status Monitoring

`GW.Televisit.SystemMonitor` continuously:
1. Polls each registered codec for its current status
2. Updates `TB_Codecs.Status` in the database
3. Detects unexpected disconnections and publishes events to Redis
4. Coordinates with the Scheduler when a codec goes offline during an active call
