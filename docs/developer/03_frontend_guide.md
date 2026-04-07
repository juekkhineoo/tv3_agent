# TeleVisit 3 — Frontend Developer Guide

## Project Location

```
src/sps.televisit3.web/
```

This is the primary, actively developed frontend. The older `SPS.Telelvisit3.Web/` scaffold is not used.

---

## Getting Started

```bash
cd src/sps.televisit3.web
npm install
cp .env.development .env.local   # edit with your environment values
npm run dev                       # starts on http://localhost:3000 (Turbopack)
```

### Production build
```bash
npm run build    # outputs to .next/standalone
npm start        # or use PM2: pm2 start ecosystem.config.js
```

---

## Directory Structure

```
sps.televisit3.web/
├── app/                        # Next.js App Router pages
│   ├── layout.tsx              # Root layout (Providers, Nav)
│   ├── page.tsx                # Root redirect
│   ├── auth/signin/            # Login page
│   ├── dashboard/              # User dashboard
│   ├── monitoring/             # Live call monitoring
│   ├── playback/               # Recording search & playback
│   ├── intercom/               # Intercom (under development)
│   ├── users/                  # User management
│   ├── roles/                  # Role & permission management
│   ├── reports/
│   │   ├── televisit/          # Televisit report
│   │   ├── utilisation/        # Utilisation report
│   │   └── downtime/           # Downtime report
│   ├── conference-policies/    # (under development)
│   ├── codec-alerts/           # (under development)
│   └── api/                    # Next.js API routes (proxies to backend)
│       ├── auth/[...nextauth]/ # NextAuth.js handler
│       ├── calls/              # Live call API proxy
│       ├── recordings/         # Recording API proxy
│       ├── users/              # User API proxy
│       ├── roles/              # Roles API proxy
│       └── reports/            # Reports API proxies
├── components/
│   ├── ui/                     # shadcn/ui base components
│   │   ├── button.tsx
│   │   ├── dialog.tsx
│   │   ├── table.tsx
│   │   ├── input.tsx
│   │   ├── select.tsx
│   │   └── ...
│   ├── layout/                 # Nav, header, sidebar
│   ├── monitoring/             # LiveCallsTable, WebRTCPlayer
│   ├── playback/               # RecordingTable, VideoPlayer
│   ├── users/                  # UserForm, UserTable
│   ├── roles/                  # RoleForm, PermissionMatrix
│   └── reports/                # ReportFilters, ReportTable
├── lib/
│   ├── api/
│   │   ├── server-api.ts       # Server-side fetch with Bearer token
│   │   ├── client-api.ts       # Client-side fetch via /api proxy
│   │   └── hooks/              # useApiSWR, useApiSWRPolling, useApiCRUD, useApiMutation
│   ├── auth/
│   │   ├── auth-options.ts     # NextAuth configuration
│   │   ├── middleware.ts        # Route protection
│   │   └── permissions.ts      # Permission helper functions
│   └── utils.ts                # cn(), date helpers
├── types/                      # TypeScript type definitions
├── middleware.ts               # Next.js middleware (route protection)
├── next.config.ts
├── tailwind.config.ts
├── components.json             # shadcn/ui config
└── ecosystem.config.js         # PM2 config
```

---

## Data Fetching Patterns

There are three separate fetching contexts. Choose the right one:

### 1. Server Components — `serverApi`

Use in `page.tsx` and other React Server Components. Automatically attaches the Bearer token from the NextAuth session.

```typescript
// app/users/page.tsx
import { serverApi } from "@/lib/api/server-api";

export default async function UsersPage() {
  const res = await serverApi<User[]>("/api/users");
  if (!res.ok) return <ErrorMessage error={res.error} />;
  return <UserTable data={res.data} />;
}
```

### 2. Client Components — SWR hooks

Use in `"use client"` components for reactive, auto-refreshing data.

```typescript
// Read-only with auto-refresh
const { data, error, isLoading } = useApiSWR<Call[]>("/api/calls/live");

// Read-only with polling interval (milliseconds)
const { data } = useApiSWRPolling<Call[]>("/api/calls/live", 10000);

// CRUD with optimistic updates
const { data, create, update, remove } = useApiCRUD<User>("/api/users");

// Ad-hoc mutations (non-CRUD)
const { mutate, isLoading } = useApiMutation<void>("/api/calls/123/hangup", "POST");
```

### 3. API Routes — `clientApi` (from server-to-server calls in API routes)

Next.js API routes call the backend `BACKEND_API_URL` using `serverApi`. Clients call the Next.js `/api/*` routes via `clientApi`.

---

## Standard API Response Shape

All hooks and fetchers return `ApiResponse<T>`:

```typescript
type ApiResponse<T> =
  | { ok: true;  data: T }
  | { ok: false; error: string };
```

Always check `res.ok` before accessing `res.data`.

---

## Adding a New Page

1. Create `app/<route>/page.tsx`
2. Add route protection if needed (see `05_authentication.md`)
3. Create a Next.js API route at `app/api/<route>/route.ts` that proxies to the backend
4. Add navigation entry in the nav component

### Minimal protected page template
```typescript
// app/my-feature/page.tsx
import { requirePermission } from "@/lib/auth/permissions";
import { serverApi } from "@/lib/api/server-api";

export default async function MyFeaturePage() {
  await requirePermission("ManageRoom"); // throws redirect if not allowed
  const res = await serverApi<MyData[]>("/api/my-endpoint");
  if (!res.ok) return <p>Error: {res.error}</p>;
  return <MyFeatureComponent data={res.data} />;
}
```

---

## Adding a New API Route

```typescript
// app/api/my-endpoint/route.ts
import { withAuth } from "@/lib/auth/middleware";
import { serverApi } from "@/lib/api/server-api";

export const GET = withAuth(async (req) => {
  const res = await serverApi<MyData[]>("/my-endpoint");
  return Response.json(res);
});
```

---

## UI Component Conventions

- Use components from `components/ui/` (shadcn/ui pattern) for all basic elements.
- Build feature-specific components in `components/<feature>/`.
- Use `cn()` from `lib/utils.ts` to merge class names: `cn("base-class", condition && "optional-class", className)`.
- Use CVA (`class-variance-authority`) for multi-variant components.
- All form components use React Hook Form `Controller` wrapping Radix/shadcn inputs, with Zod resolvers.

---

## Forms Pattern

```typescript
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

const schema = z.object({
  name: z.string().min(1, "Name is required"),
  email: z.string().email(),
});
type FormData = z.infer<typeof schema>;

function MyForm() {
  const form = useForm<FormData>({ resolver: zodResolver(schema) });

  const onSubmit = async (data: FormData) => {
    const res = await clientApi.post("/api/users", data);
    if (!res.ok) form.setError("root", { message: res.error });
  };

  return (
    <form onSubmit={form.handleSubmit(onSubmit)}>
      <input {...form.register("name")} />
      {form.formState.errors.name && <p>{form.formState.errors.name.message}</p>}
    </form>
  );
}
```

---

## Tables Pattern

Tables use **TanStack Table v8** with custom `DataTable` wrapper:

```typescript
import { useReactTable, getCoreRowModel, getSortedRowModel } from "@tanstack/react-table";

const table = useReactTable({
  data,
  columns,
  getCoreRowModel: getCoreRowModel(),
  getSortedRowModel: getSortedRowModel(),
});
```

---

## Live Monitoring Specifics

- `app/monitoring/page.tsx` — server renders the shell
- `components/monitoring/LiveCallsTable.tsx` — client component using `useApiSWRPolling` with `NEXT_PUBLIC_LIVE_MONITORING_INTERVAL` (default 10,000 ms)
- `components/monitoring/WebRTCPlayer.tsx` — Dialog-based player using WHEP

### WebRTC player config (env vars)
```
NEXT_PUBLIC_STREAM_BASE_URL=http://11.1.2.84:18889
NEXT_PUBLIC_WEBRTC_MAX_404_RETRIES=3      # max retries when stream not yet ready
NEXT_PUBLIC_WEBRTC_RETRY_DELAY_MS=2000    # ms between retries
```

When a call row is clicked, the player connects to:
```
{NEXT_PUBLIC_STREAM_BASE_URL}/{callId}/whep
```
It retries on 404 (stream path not yet created by VideoEngineManager) up to `MAX_404_RETRIES` times, and retries indefinitely on other network errors.

---

## Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `NEXTAUTH_URL` | Yes | Full URL of the Next.js app |
| `NEXTAUTH_SECRET` | Yes | Random secret for NextAuth JWT signing |
| `BACKEND_API_URL` | Yes | Base URL of `SystemManager` REST API |
| `NEXT_PUBLIC_STREAM_BASE_URL` | Yes | Base URL of MediaMTX WHEP server |
| `NEXT_PUBLIC_LIVE_MONITORING_INTERVAL` | No | Polling interval in ms (default: 10000) |
| `NEXT_PUBLIC_WEBRTC_MAX_404_RETRIES` | No | WebRTC 404 retry count (default: 3) |
| `NEXT_PUBLIC_WEBRTC_RETRY_DELAY_MS` | No | WebRTC retry delay in ms (default: 2000) |
