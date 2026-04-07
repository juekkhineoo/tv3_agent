# TeleVisit 3 — Deployment Guide

## System Requirements

| Component | Requirement |
|---|---|
| Frontend | Node.js 20+, PM2 |
| Backend API | Windows Server, IIS, .NET Framework 4.x |
| Scheduler | Windows Server, .NET Framework 4.x |
| VideoEngineManager | Windows Server, .NET 8 Runtime |
| Recorder / Proxy | Java 11+ JRE |
| Database | SQL Server 2019+ |
| Redis | Redis 6+ (Linux or Windows) |
| MediaMTX | Any OS, mediamtx binary |

---

## Frontend Deployment (`sps.televisit3.web`)

### 1. Build
```bash
cd src/sps.televisit3.web
npm install
npm run build
```
Output: `.next/standalone/` — self-contained Node.js server.

### 2. Configure Environment
Create `.env.production` (or set OS environment variables):
```env
NEXTAUTH_URL=https://your-domain.com
NEXTAUTH_SECRET=<random-long-string>
BACKEND_API_URL=http://11.1.2.81:5600
NEXT_PUBLIC_STREAM_BASE_URL=http://11.1.2.84:18889
NEXT_PUBLIC_LIVE_MONITORING_INTERVAL=10000
NEXT_PUBLIC_WEBRTC_MAX_404_RETRIES=3
NEXT_PUBLIC_WEBRTC_RETRY_DELAY_MS=2000
```

### 3. Start with PM2
```bash
pm2 start ecosystem.config.js
pm2 save           # persist across reboots
pm2 startup        # generate startup script
```

**`ecosystem.config.js`:**
```javascript
module.exports = {
  apps: [{
    name: "tv3-web",
    script: ".next/standalone/server.js",
    instances: 1,
    exec_mode: "fork",
    max_memory_restart: "500M",
    env: { PORT: 3000, NODE_ENV: "production" }
  }]
};
```

### 4. Reverse Proxy (nginx/IIS ARR)
Point `https://your-domain.com` → `http://localhost:3000`.

For IIS Application Request Routing:
- Install ARR and URL Rewrite modules
- Create a reverse proxy rule to `localhost:3000`

---

## Backend API Deployment (`GW.Televisit.SystemManager`)

### 1. Publish (Visual Studio)
- Right-click `GW.Televisit.SystemManager` → Publish → File System
- Target: `C:\Publish\SystemManager\`

### 2. IIS Configuration
1. Create a new Application Pool: `.NET CLR v4.0`, `Integrated` pipeline mode
2. Create a new Web Application in IIS, pointing to `C:\Publish\SystemManager\`
3. Set the App Pool identity with appropriate SQL Server permissions

### 3. App.config
Set the connection string transform for Release:
```xml
<!-- App.Release.config -->
<connectionStrings>
  <add name="TelevisitDb"
       connectionString="Server=SQLSERVER;Database=TeleVisitDb;Integrated Security=True;"
       providerName="System.Data.SqlClient" />
</connectionStrings>
```

Set other values: Redis connection string, NLog targets, Application Insights key.

---

## Scheduler Deployment (`GW.Televisit.Scheduler`)

### 1. Publish
Publish to `C:\Publish\Scheduler\`

### 2. Launch Scripts
Each instance is started via a `.bat` script:
```bat
REM StartSchedulerA.bat
cd C:\Publish\Scheduler
GW.Televisit.Scheduler.exe --instance=A --port=5700
```

### 3. Run as Windows Service (optional)
```powershell
sc.exe create "TV3-SchedulerA" binpath= "C:\Publish\Scheduler\GW.Televisit.Scheduler.exe --instance=A" start= auto
sc.exe start "TV3-SchedulerA"
```

---

## VideoEngineManager Deployment

### 1. Publish
```bash
cd src/SPS.Televisit3.VideoEngineManager
dotnet publish -c Release -o C:\Publish\VideoEngineManager
```

### 2. Configure
Edit `C:\Publish\VideoEngineManager\appsettings.json`:
```json
{
  "ApiSettings": { "BaseUrl": "http://11.1.2.81:5600", "JwtToken": "..." },
  "MediaMtxSettings": { "BaseUrl": "http://11.1.2.84:9997" },
  "DatabaseSettings": { "ConnectionString": "Server=SQLSERVER;Database=TeleVisitDb;..." },
  "PollingSettings": { "IntervalMs": 5000 },
  "UseChangeTracking": true
}
```

### 3. Install as Windows Service
```powershell
sc.exe create "TV3-VideoEngineManager" `
  binpath= "C:\Publish\VideoEngineManager\SPS.Televisit3.VideoEngineManager.exe" `
  start= auto

sc.exe start "TV3-VideoEngineManager"
```

---

## SQL Server Setup

### 1. Create Database
```sql
CREATE DATABASE TeleVisitDb;
```

### 2. Run EF Migrations
From the `GW.Televisit.Models` project, run Entity Framework migrations:
```
Update-Database -ConnectionString "Server=...;Database=TeleVisitDb;..." -ConnectionProviderName "System.Data.SqlClient"
```

Or apply the generated migration SQL scripts directly.

### 3. Enable Change Tracking (required for VideoEngineManager)
```sql
ALTER DATABASE TeleVisitDb SET CHANGE_TRACKING = ON
  (CHANGE_RETENTION = 2 DAYS, AUTO_CLEANUP = ON);

ALTER TABLE TB_Calls ENABLE CHANGE_TRACKING WITH (TRACK_COLUMNS_UPDATED = OFF);
```

### 4. Seed Initial Data
Run seed scripts from `sps.televisit3.mockdataseed/`:
```bash
sqlcmd -S SQLSERVER -d TeleVisitDb -i insert_calls.sql
```

---

## Redis Setup

### Linux (recommended)
```bash
apt install redis-server
systemctl enable --now redis
```

### Windows
Use the `Redis-x64` MSI installer. Default port: `6379`.

### Verify
```bash
redis-cli ping   # should return PONG
```

---

## MediaMTX Setup

### 1. Download
Get the latest `mediamtx` binary from the MediaMTX GitHub releases.

### 2. Configure (`mediamtx.yml`)
```yaml
api: yes
apiAddress: :9997

webrtcAddress: :18889

paths:
  all:
    # paths are dynamically added/removed by VideoEngineManager
```

### 3. Run
```bash
./mediamtx mediamtx.yml
```

Or install as a system service.

---

## Environment Variables Summary

### Frontend
| Variable | Example Value |
|---|---|
| `NEXTAUTH_URL` | `https://tv3.example.com` |
| `NEXTAUTH_SECRET` | `<random 32+ char string>` |
| `BACKEND_API_URL` | `http://11.1.2.81:5600` |
| `NEXT_PUBLIC_STREAM_BASE_URL` | `http://11.1.2.84:18889` |
| `NEXT_PUBLIC_LIVE_MONITORING_INTERVAL` | `10000` |
| `NEXT_PUBLIC_WEBRTC_MAX_404_RETRIES` | `3` |
| `NEXT_PUBLIC_WEBRTC_RETRY_DELAY_MS` | `2000` |

---

## Health Checks

| Service | Check |
|---|---|
| Frontend | `GET http://localhost:3000/` → 200 |
| SystemManager API | `GET http://api-host:5600/api/ping` or check IIS app pool |
| MediaMTX | `GET http://mediamtx-host:9997/v3/paths/list` |
| VideoEngineManager | Windows Service status: `sc query TV3-VideoEngineManager` |
| Redis | `redis-cli ping` |
| SQL Server | SQL Server service running, DB reachable |
