# TeleVisit 3 — Live Monitoring

## Overview

The Live Monitoring page shows all video visits currently in progress at your facility. You can see who is in each call, how long it has been running, and watch the live video stream for any active call.

**Required permission:** `ViewLive` or `ViewLiveNoAudio`

---

## Opening Live Monitoring

Click **Live Monitoring** in the top navigation bar.

The page loads a table of all currently active calls. The table refreshes automatically every 10 seconds.

---

## Understanding the Calls Table

Each row in the table represents one active video visit.

| Column | Description |
|---|---|
| **Booking ID** | The unique reference number for this visit booking |
| **Schedule Type** | The type of visit (e.g., Standard, Legal, Medical) |
| **Scheduled Time** | When the visit was originally scheduled |
| **Registration Time** | When the visit was registered/confirmed |
| **Duration** | How long the call has been running |
| **Status** | Current call status (e.g., Active, Connecting) |
| **Participants** | Names or IDs of the inmate and visitor(s) in the call |

---

## Watching a Live Stream

To watch the live video of an active call:

1. Click anywhere on the call's row in the table.
2. A video player window will open.
3. The stream will start playing automatically. There may be a brief delay of a few seconds while the stream connects.

If your role is ViewLiveNoAudio, you can view streams but without audio.

### Stream is loading or spinning

The system may take a few seconds to connect the live stream. Wait up to 10 seconds. If the stream does not load:

- The call may have just started and the stream is still being established. Try again in a moment.
- If the issue persists, contact your system administrator (see Troubleshooting guide).

### Closing the video player

Click the **X** button or press **Escape** to close the video player window. The live call continues unaffected.

---

## Controlling an Active Session

If you have the **ControlSession** permission, additional controls may appear when viewing a call:

| Action | Description |
|---|---|
| **Hangup** | End the active call |
| **Intervene** | Join the call as an operator |
| **Intercom** | Open a one-way or two-way audio intercom to the room |
| **Mute** | Mute audio to or from the codec hardware |

---

## Call Statuses

| Status | Meaning |
|---|---|
| **Active** | Call is live and in progress |
| **Connecting** | Call is being established |
| **Completed** | Call has ended and will disappear from this list shortly |

---

## Automatic Refresh

The monitoring table updates automatically every 10 seconds. You do not need to manually refresh the page. New calls will appear and ended calls will disappear as they occur.

---

## Tips

- If the table is empty, there are no active calls at this time.
- You can sort the table by clicking on any column header.
- The Duration column shows elapsed call time and updates with each refresh.
