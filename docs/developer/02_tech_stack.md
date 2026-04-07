# TeleVisit 3 — Tech Stack Reference

## Frontend (`sps.televisit3.web`)

### Core Framework
| Technology | Version | Purpose |
|---|---|---|
| **Next.js** | 15 (App Router) | React framework with SSR, API routes, file-based routing |
| **React** | 19 | UI component library |
| **TypeScript** | 5 | Statically typed JavaScript |
| **Turbopack** | (bundled with Next 15) | Fast dev-server bundler |

### UI & Styling
| Technology | Purpose |
|---|---|
| **Tailwind CSS v4** | Utility-first CSS framework |
| **Radix UI** (`@radix-ui/*`) | Accessible, unstyled UI primitives (Dialog, Select, DropdownMenu, etc.) |
| **shadcn/ui** | Component library pattern built on Radix + Tailwind |
| **Lucide React** | Icon set |
| `class-variance-authority` (CVA) | Variant-based component styling |
| `tailwind-merge` | Safely merge Tailwind class names |
| `clsx` | Conditional class name utility |

### Forms & Validation
| Technology | Purpose |
|---|---|
| **React Hook Form** | Performant, uncontrolled form state management |
| **Zod** | Schema-based runtime validation; also drives TypeScript types |

### Data Fetching & State
| Technology | Purpose |
|---|---|
| **SWR** | Data fetching with stale-while-revalidate caching |
| Custom `useApiSWR` | SWR wrapper with standardised `ApiResponse<T>` shape |
| Custom `useApiSWRPolling` | SWR with auto-refresh interval (live monitoring) |
| Custom `useApiCRUD` | Optimistic create/update/delete mutations |
| Custom `useApiMutation` | Ad-hoc mutation wrapper |

### Tables
| Technology | Purpose |
|---|---|
| **TanStack Table v8** | Headless, sortable, filterable data tables |

### Auth
| Technology | Purpose |
|---|---|
| **NextAuth.js v4** | Session management with Credentials provider |
| JWT strategy | Stateless session tokens with custom fields |

### Select / Multi-Select
| Technology | Purpose |
|---|---|
| `react-select` | Rich single/multi select component |
| `multiselector` | Multi-select variant |

### Deployment
| Technology | Purpose |
|---|---|
| **PM2** | Production process manager, `ecosystem.config.js` (fork mode, port 3000, 500 MB memory limit, auto-restart) |
| `output: "standalone"` | Next.js standalone build — self-contained Node.js server |

---

## Backend API (`GW.Televisit.SystemManager`)

### Core
| Technology | Version | Purpose |
|---|---|---|
| **ASP.NET Web API** | .NET Framework 4.x | REST API framework |
| **C#** | — | Primary language |
| **IIS** | — | Hosting |

### Data Access
| Technology | Purpose |
|---|---|
| **Entity Framework** | Code First ORM, migrations, `DbContext` |
| **SQL Server** | Primary relational database |
| `TelevisitDbContext` | Central EF context with all entity `DbSet<T>` registrations |

### Authentication
| Technology | Purpose |
|---|---|
| OAuth 2.0 (custom) | `ApplicationOAuthServerProvider` issues Bearer tokens |
| JWT Bearer | Token validation middleware |

### Logging & Monitoring
| Technology | Purpose |
|---|---|
| **NLog** | Structured logging to files and console |
| **Application Insights** | Azure telemetry/diagnostics |

---

## Background Services

### `GW.Televisit.Scheduler`
| Technology | Purpose |
|---|---|
| ASP.NET Web API (.NET Framework) | REST surface for scheduler commands |
| **SignalR** | Real-time push to clients/hubs |
| Redis pub/sub | Event-driven coordination |
| `StackExchange.Redis` | Redis client |
| Rx.NET (Reactive Extensions) | Reactive observable streams over Redis |

### `GW.Televisit.SystemMonitor`
| Technology | Purpose |
|---|---|
| ASP.NET Web API (.NET Framework) | Monitoring REST surface |
| NLog | Logging |

### `SPS.Televisit3.VideoEngineManager`
| Technology | Purpose |
|---|---|
| **.NET 8 `BackgroundService`** | Long-running hosted Windows Service |
| **EF Core** | SQL Server access (change tracking queries) |
| `HttpClient` | MediaMTX REST API calls |
| SQL Server Change Tracking | Efficient detection of new/closed calls |

---

## Streaming & Media Infrastructure

| Technology | Purpose |
|---|---|
| **MediaMTX** | Open-source WebRTC/WHEP/RTSP media server |
| **WebRTC** | Browser-based live video stream delivery |
| **WHEP** | WebRTC HTTP Egress Protocol — browser pulls stream from MediaMTX |
| Java streaming proxy | Stream relay between codec hardware and MediaMTX |
| Java recorder | Captures call streams to disk; references stored in `TB_Recordings` |

---

## Codec Hardware Layer

| Library | Hardware Supported |
|---|---|
| `GW.Televisit.Codecs.SX` | Cisco SX series codecs |
| `GW.Televisit.Codecs.MX` | Cisco MX series codecs |
| `GW.Televisit.Codecs.RMB` | RMB codecs |
| `Nete2.RoomOSLib` | Cisco RoomOS devices |
| `Nete2.DeviceLib` / `Nete2.MXLib` / `Nete2.TCLib` | Nete2 device, MX, and TC libraries |

All codec drivers implement the common `ICodec` interface (see `09_codec_integration.md`).

---

## Conferencing

| Technology | Purpose |
|---|---|
| **Pexip** | Enterprise video conferencing platform |
| VMR (Virtual Meeting Room) | Each active call gets a Pexip VMR created/destroyed by `SystemMonitor` |

---

## Messaging

| Technology | Purpose |
|---|---|
| **Redis** | In-memory pub/sub message broker |
| `StackExchange.Redis` | .NET Redis client |
| **Rx.NET** | Reactive Extensions — observable streams over Redis channels |
| `GW.MessageBus.*` | Custom message bus abstraction (`GW.MessageBus.Core`, `.Client`, `.Service`) |

---

## Development Tools

| Tool | Purpose |
|---|---|
| Visual Studio | C# solution development (`GW.Televisit3.sln`) |
| VS Code / Cursor | Frontend TypeScript development |
| ESLint | TypeScript/React linting (`eslint.config.mjs`) |
| Zod | Runtime schema validation and static type generation |
| SQL seed scripts | Test data insertion (`sps.televisit3.mockdataseed/`) |
| Client Simulator | `GW.Televisit.ClientSimulator` — headless call participant for testing |
| Door Controller Simulator | `GW.Televisit.DoorCtrlSimulator` — mock door hardware |

---

## Key Environment Variables

### Frontend (`.env`)
```
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=<secret>
BACKEND_API_URL=http://11.1.2.81:5600
NEXT_PUBLIC_STREAM_BASE_URL=http://11.1.2.84:18889
NEXT_PUBLIC_LIVE_MONITORING_INTERVAL=10000
NEXT_PUBLIC_WEBRTC_MAX_404_RETRIES=3
NEXT_PUBLIC_WEBRTC_RETRY_DELAY_MS=2000
```

### VideoEngineManager (`appsettings.json`)
```json
{
  "ApiSettings": { "BaseUrl": "...", "JwtToken": "..." },
  "MediaMtxSettings": { "BaseUrl": "http://...:9997" },
  "DatabaseSettings": { "ConnectionString": "..." },
  "PollingSettings": { "IntervalMs": 5000 },
  "UseChangeTracking": true
}
```
