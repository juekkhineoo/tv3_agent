# TeleVisit 3 — Backend API Reference

## Base URL

```
http://<server>:5600
```

Configured via `BACKEND_API_URL` in the frontend `.env`.

---

## Authentication

All API endpoints require a Bearer token obtained from the OAuth endpoint.

### Obtain Token

```http
POST /token
Content-Type: application/x-www-form-urlencoded

grant_type=password&username=<user>&password=<pass>&client_id=<id>
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 86399
}
```

Include the token in all subsequent requests:
```
Authorization: Bearer eyJ...
```

---

## API Controllers

### Live Monitor

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/livemonitorcalls` | Returns all currently active (in-progress) calls |
| `GET` | `/api/livemonitorcalls/{id}` | Returns a single active call by ID |

**Live call object fields:**
- `callId` — unique call identifier (used as MediaMTX stream path)
- `bookingId` — booking/schedule reference
- `scheduleType` — type of visit (standard, legal, etc.)
- `scheduleTime` / `registrationTime` — scheduled/registered timestamps
- `duration` — elapsed duration
- `status` — call status string
- `participants` — array of participant objects

---

### Calls (Completed)

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/calls` | Paginated list of completed calls |
| `GET` | `/api/calls/{id}` | Single completed call |
| `GET` | `/api/calls/exported` | Calls marked as exported |

---

### Schedules

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/schedules` | List all schedules |
| `GET` | `/api/schedules/{id}` | Single schedule |
| `POST` | `/api/schedules` | Create a new schedule |
| `PUT` | `/api/schedules/{id}` | Update a schedule |
| `DELETE` | `/api/schedules/{id}` | Delete a schedule |

---

### Users

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/users` | List all users |
| `GET` | `/api/users/{id}` | Single user |
| `GET` | `/api/users/current` | Currently authenticated user with role/permission data |
| `POST` | `/api/users` | Create a user |
| `PUT` | `/api/users/{id}` | Update a user |
| `DELETE` | `/api/users/{id}` | Delete a user |

---

### Roles

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/roles` | List all roles with their permission assignments |
| `GET` | `/api/roles/{id}` | Single role |
| `POST` | `/api/roles` | Create a role |
| `PUT` | `/api/roles/{id}` | Update a role |
| `DELETE` | `/api/roles/{id}` | Delete a role |

---

### Permissions

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/permissions` | List all available permissions |

---

### Codecs

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/codecs` | List all codec devices |
| `GET` | `/api/codecs/{id}` | Single codec |
| `POST` | `/api/codecs` | Register a codec |
| `PUT` | `/api/codecs/{id}` | Update codec config |
| `DELETE` | `/api/codecs/{id}` | Remove a codec |

---

### Codec Locations

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/codeclocations` | List all codec location mappings |
| `GET` | `/api/codeclocations/{id}` | Single codec location |

---

### Cluster Locations

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/clusterlocations` | List cluster locations |

---

### Institution Locations

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/institutionlocations` | List institution locations |

---

### Room Locations

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/roomlocations` | List room locations |

---

### Housing Units

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/housingunits` | List housing units |

---

### Recordings

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/recordings` | Search recordings (query params: dateFrom, dateTo, keyword, sortBy, sortDir) |
| `GET` | `/api/recordings/{id}` | Single recording metadata |
| `GET` | `/api/recordings/{id}/stream` | Stream recording file for playback |
| `GET` | `/api/recordings/{id}/download` | Download recording file |

---

### Recording Storages

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/recordingstorages` | List recording storage locations |

---

### Conference Policies

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/conferencepolicies` | List all conference policies |
| `POST` | `/api/conferencepolicies` | Create a conference policy |
| `PUT` | `/api/conferencepolicies/{id}` | Update a conference policy |

---

### Contacts / Visitors / Inmates

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/contacts` | List contacts |
| `GET` | `/api/visitors` | List visitors |
| `GET` | `/api/inmates` | List inmates |

---

### Door Controllers

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/doorcontrollers` | List door controllers |
| `GET` | `/api/doorcontrollers/{id}` | Single door controller |

---

### System Downtimes

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/systemdowntimes` | List scheduled system downtime windows |
| `POST` | `/api/systemdowntimes` | Create a downtime window |
| `PUT` | `/api/systemdowntimes/{id}` | Update a downtime window |
| `DELETE` | `/api/systemdowntimes/{id}` | Delete a downtime window |

---

### Reports

#### Televisit Report
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/reports/televisit` | Televisit session report (params: dateFrom, dateTo, filters) |

#### Utilisation Report
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/reports/utilisation` | Codec/room utilisation report |

#### Downtime Report
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/reports/downtime` | System downtime report |

---

### Client Configuration

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/clientconfigurations` | Returns system-level configuration for clients |

---

### VOD Upload

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/voduploads` | Upload a Video-on-Demand file |
| `GET` | `/api/voduploads` | List VOD uploads |

---

### User Status

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/userstatus` | Returns current status of operator users |

---

### VMS Integration

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/vms` | VMS (Visitor Management System) integration endpoint |

---

### SQL Server Change Tracking

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/changetracking` | Returns change tracking data for sync (used by VideoEngineManager) |

---

## Common Query Parameters

| Parameter | Type | Description |
|---|---|---|
| `page` | int | Page number (1-based) |
| `pageSize` | int | Records per page |
| `sortBy` | string | Field name to sort by |
| `sortDir` | `asc` / `desc` | Sort direction |
| `dateFrom` | ISO 8601 | Start date filter |
| `dateTo` | ISO 8601 | End date filter |
| `keyword` | string | Keyword search filter |

---

## Standard Error Response

```json
{
  "message": "Descriptive error message",
  "code": 400
}
```

HTTP status codes follow REST conventions: `200 OK`, `201 Created`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `500 Internal Server Error`.
