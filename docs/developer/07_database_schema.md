# TeleVisit 3 — Database Schema

## Database Technology

- **DBMS**: Microsoft SQL Server
- **ORM**: Entity Framework (Code First)
- **DbContext**: `TelevisitDbContext` in `GW.Televisit.Models`
- **Connection Strings**: Per-environment in `App.Debug.config`, `App.Release.config`, etc.

---

## Core Tables

### `TB_Calls` — Completed and Active Calls

Stores every video call session.

| Column | Type | Description |
|---|---|---|
| `CallId` | bigint PK | Unique call identifier |
| `ScheduleId` | bigint FK | Link to `TB_Schedules` |
| `StartTime` | datetime | When the call began |
| `EndTime` | datetime | When the call ended (null if active) |
| `Duration` | int | Duration in seconds |
| `Status` | nvarchar | Call status (Active, Completed, Cancelled, etc.) |
| `ScheduleType` | nvarchar | Type of visit (Standard, Legal, Medical, etc.) |
| `CreatedAt` | datetime | Record creation time |
| `IsExported` | bit | Whether call data has been exported |
| `InstitutionId` | bigint FK | Facility/institution |

---

### `TB_Schedules` — Scheduled Visit Appointments

| Column | Type | Description |
|---|---|---|
| `ScheduleId` | bigint PK | Unique schedule ID |
| `ScheduleType` | nvarchar | Type of visit |
| `ScheduledTime` | datetime | Planned start time |
| `Duration` | int | Planned duration (minutes) |
| `Status` | nvarchar | Schedule status |
| `InmateId` | bigint FK | Link to inmate |
| `RoomId` | bigint FK | Room assigned |
| `InstitutionId` | bigint FK | Facility |
| `CreatedBy` | bigint FK | User who created the schedule |
| `CreatedAt` | datetime | |
| `UpdatedAt` | datetime | |

---

### `TB_Schedule_Participants` — Participants in a Schedule

| Column | Type | Description |
|---|---|---|
| `Id` | bigint PK | |
| `ScheduleId` | bigint FK | Link to `TB_Schedules` |
| `ParticipantType` | nvarchar | Inmate, Visitor, Operator |
| `ParticipantId` | bigint | ID of participant in their respective table |
| `IsConfirmed` | bit | |

---

### `TB_Call_Participants` — Participants in an Active/Completed Call

| Column | Type | Description |
|---|---|---|
| `Id` | bigint PK | |
| `CallId` | bigint FK | Link to `TB_Calls` |
| `ParticipantType` | nvarchar | |
| `ParticipantId` | bigint | |
| `JoinTime` | datetime | |
| `LeaveTime` | datetime | |

---

### `TB_Users` — System Users (Operators/Admins)

| Column | Type | Description |
|---|---|---|
| `UserId` | bigint PK | |
| `Username` | nvarchar | Login username |
| `PasswordHash` | nvarchar | Hashed password |
| `FirstName` | nvarchar | |
| `LastName` | nvarchar | |
| `Email` | nvarchar | |
| `IsActive` | bit | Enabled/disabled |
| `CreatedAt` | datetime | |
| `LastLoginAt` | datetime | |

---

### `TB_Roles` — User Roles

| Column | Type | Description |
|---|---|---|
| `RoleId` | bigint PK | |
| `RoleName` | nvarchar | E.g. "Administrator", "Visit Operator 1" |
| `Description` | nvarchar | |

---

### `TB_User_Roles` — User-to-Role Assignment

| Column | Type | Description |
|---|---|---|
| `Id` | bigint PK | |
| `UserId` | bigint FK | |
| `RoleId` | bigint FK | |

---

### `TB_Permissions` — Available Permissions

| Column | Type | Description |
|---|---|---|
| `PermissionId` | bigint PK | |
| `PermissionName` | nvarchar | E.g. "ViewLive", "Playback" |
| `Description` | nvarchar | |

---

### `TB_Cfg_Role_Permission` — Role-to-Permission Assignment

| Column | Type | Description |
|---|---|---|
| `Id` | bigint PK | |
| `RoleId` | bigint FK | |
| `PermissionId` | bigint FK | |

---

### `TB_User_Locations` — User-to-Institution Access

| Column | Type | Description |
|---|---|---|
| `Id` | bigint PK | |
| `UserId` | bigint FK | |
| `InstitutionId` | bigint FK | Which institution the user can access |

---

### `TB_Codecs` — Hardware Video Codecs

| Column | Type | Description |
|---|---|---|
| `CodecId` | bigint PK | |
| `Name` | nvarchar | Display name |
| `Model` | nvarchar | SX, MX, RMB, RoomOS |
| `IpAddress` | nvarchar | Network address |
| `Status` | nvarchar | Online, Offline, InCall, etc. |
| `LocationId` | bigint FK | Link to codec location |
| `IsActive` | bit | |

---

### `TB_Codec_Locations` — Codec Placement

| Column | Type | Description |
|---|---|---|
| `LocationId` | bigint PK | |
| `LocationName` | nvarchar | |
| `RoomId` | bigint FK | |
| `InstitutionId` | bigint FK | |

---

### `TB_Rooms` — Physical Visitation Rooms

| Column | Type | Description |
|---|---|---|
| `RoomId` | bigint PK | |
| `RoomName` | nvarchar | |
| `RoomType` | nvarchar | |
| `InstitutionId` | bigint FK | |
| `IsActive` | bit | |

---

### `TB_Recordings` — Recording Metadata

| Column | Type | Description |
|---|---|---|
| `RecordingId` | bigint PK | |
| `CallId` | bigint FK | |
| `FileName` | nvarchar | File name on disk |
| `StoragePath` | nvarchar | Full path or URL |
| `StorageId` | bigint FK | Link to `TB_Recording_Storages` |
| `Duration` | int | Seconds |
| `FileSize` | bigint | Bytes |
| `CreatedAt` | datetime | |

---

### `TB_Conference_Policies` — Recording/Policy Configuration

| Column | Type | Description |
|---|---|---|
| `PolicyId` | bigint PK | |
| `PolicyName` | nvarchar | |
| `RecordingEnabled` | bit | Default recording on/off |
| `ScheduleType` | nvarchar | Which visit type this applies to |

---

### `TB_System_Downtimes` — Planned Outage Windows

| Column | Type | Description |
|---|---|---|
| `DowntimeId` | bigint PK | |
| `StartTime` | datetime | |
| `EndTime` | datetime | |
| `Reason` | nvarchar | Description of maintenance |
| `CreatedBy` | bigint FK | |

---

### `TB_Audit_Logs` — Audit Trail

| Column | Type | Description |
|---|---|---|
| `AuditId` | bigint PK | |
| `UserId` | bigint FK | Who performed the action |
| `Action` | nvarchar | Action name |
| `EntityType` | nvarchar | Table/entity affected |
| `EntityId` | nvarchar | ID of affected record |
| `Timestamp` | datetime | |
| `Details` | nvarchar(max) | JSON or text details |

---

### `TB_Door_Controllers` — Physical Door Hardware

| Column | Type | Description |
|---|---|---|
| `ControllerId` | bigint PK | |
| `Name` | nvarchar | |
| `IpAddress` | nvarchar | |
| `RoomId` | bigint FK | |
| `IsActive` | bit | |

---

## Archive Tables

Most primary tables have corresponding archive tables (e.g., `TB_Calls_Archive`, `TB_Schedules_Archive`) used for data retention. These mirror the structure of the source table.

---

## Change Tracking

SQL Server **Change Tracking** is enabled on key tables (primarily `TB_Calls`) to allow efficient detection of new/modified rows without full table scans. The `VideoEngineManager` service queries `CHANGETABLE(CHANGES ...)` to detect call state changes and update MediaMTX paths accordingly.

---

## Entity Framework Usage

Models are defined in `GW.Televisit.Models`. Key patterns:

```csharp
// TeleVisitDbContext.cs
public class TelevisitDbContext : DbContext
{
    public DbSet<Call> Calls { get; set; }
    public DbSet<Schedule> Schedules { get; set; }
    public DbSet<User> Users { get; set; }
    public DbSet<Role> Roles { get; set; }
    public DbSet<Codec> Codecs { get; set; }
    public DbSet<Recording> Recordings { get; set; }
    // ...
}
```

The connection string is resolved from `App.config` (or the per-environment config transform) using key `TelevisitDb`.
