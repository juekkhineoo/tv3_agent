# TeleVisit 3 — Authorization (RBAC)

## Overview

TeleVisit 3 uses a Role-Based Access Control (RBAC) system. Users are assigned one or more roles; each role has a set of permissions. The union of all permissions across all of a user's roles is stored in the session JWT and enforced at multiple layers.

---

## Permissions Reference

There are 10 granular permissions:

| Permission | Description |
|---|---|
| `ControlSession` | Control active call sessions (hangup, intervene, intercom) |
| `Download` | Download recording files |
| `ManageAddressBook` | Manage inmate/visitor contacts and address book |
| `ManageRoom` | Manage rooms, codecs, and hardware configuration |
| `ManageUser` | Create, update, and delete users |
| `OverrideRecordingPolicy` | Override the system's recording policy for a session |
| `Playback` | View and play back recorded sessions |
| `UpdateSessionParams` | Modify session parameters during an active call |
| `ViewLive` | View the live call monitoring page and streams |
| `ViewLiveNoAudio` | View live streams without audio (limited monitoring) |

---

## Built-in Roles

| Role | Typical Permissions |
|---|---|
| Administrator | All permissions |
| Visit Manager | ManageUser, ManageRoom, ManageAddressBook, ViewLive, Playback, Download |
| Visit Operator 1 | ControlSession, ViewLive, Playback |
| Visit Operator 2 | ViewLive, Playback |
| Visit Supervisor | ViewLive, ViewLiveNoAudio, Playback |
| Z1, Z2, Z3 | Custom / restricted sets |

Roles and their permission assignments are managed via the `TB_Roles` and `TB_Cfg_Role_Permission` database tables.

---

## Enforcement Layers

Authorization is enforced at four layers. All four should be used for complete protection.

### Layer 1 — Middleware (Route Level)

`middleware.ts` blocks unauthenticated access before any page or API route renders.

```typescript
// middleware.ts
export { default } from "next-auth/middleware";
export const config = { matcher: ["/dashboard/:path*", "/monitoring/:path*", ...] };
```

This only checks that a valid session exists; it does not check specific permissions.

---

### Layer 2 — Server Components (`requirePermission`)

Use in `page.tsx` to gate entire pages by permission. Throws a redirect if the user lacks the permission.

```typescript
// app/playback/page.tsx
import { requirePermission } from "@/lib/auth/permissions";

export default async function PlaybackPage() {
  await requirePermission("Playback");
  // render page...
}
```

Multiple permissions (any-of):
```typescript
await requirePermission(["ViewLive", "ViewLiveNoAudio"]);
```

---

### Layer 3 — API Routes (`withAuth`)

Wraps API route handlers. Returns `403` if the user lacks the required permission.

```typescript
// app/api/recordings/route.ts
import { withAuth } from "@/lib/auth/middleware";

export const GET = withAuth(
  async (req) => { /* handler */ },
  { requiredPermission: "Playback" }
);
```

Without a `requiredPermission`, `withAuth` only checks that the user is authenticated.

---

### Layer 4 — Client Components

#### `useHasPermission` hook

```typescript
"use client";
import { useHasPermission } from "@/lib/auth/permissions";

function DownloadButton({ recordingId }) {
  const canDownload = useHasPermission("Download");
  if (!canDownload) return null;
  return <button>Download</button>;
}
```

#### `<RequirePermission>` component

```tsx
import { RequirePermission } from "@/components/auth/RequirePermission";

<RequirePermission permission="ControlSession">
  <HangupButton callId={callId} />
</RequirePermission>
```

The component renders `null` (nothing) if the user lacks the permission.

---

## Permission Checking Utilities

```typescript
// lib/auth/permissions.ts

// Server-side: checks session, throws redirect if missing permission
export async function requirePermission(permission: string | string[]): Promise<void>

// Server-side: returns boolean (no redirect)
export async function hasPermission(permission: string | string[]): Promise<boolean>

// Client-side hook: returns boolean
export function useHasPermission(permission: string | string[]): boolean

// Check if user has ALL listed permissions
export function useHasAllPermissions(permissions: string[]): boolean
```

---

## Route → Permission Mapping

| Route | Required Permission |
|---|---|
| `/monitoring` | `ViewLive` or `ViewLiveNoAudio` |
| `/monitoring` (audio stream) | `ViewLive` |
| `/playback` | `Playback` |
| `/playback` (download) | `Download` |
| `/users` | `ManageUser` |
| `/roles` | `ManageUser` |
| `/reports/*` | `Playback` (minimum) |
| `/intercom` | `ControlSession` |
| Session control actions | `ControlSession` |
| Recording policy override | `OverrideRecordingPolicy` |

---

## Adding a New Permission-Protected Feature

1. **Backend**: Add the permission to `TB_Permissions` and assign it to appropriate roles in `TB_Cfg_Role_Permission`.
2. **Frontend session**: The permission will appear in `session.user.permissions[]` automatically after next login (it's fetched from `/api/roles/` during auth).
3. **Page**: Add `await requirePermission("YourPermission")` at the top of the server component.
4. **API route**: Add `{ requiredPermission: "YourPermission" }` to the `withAuth` wrapper.
5. **UI**: Use `useHasPermission("YourPermission")` or `<RequirePermission>` to show/hide UI elements.

---

## Debugging Permissions

1. Check the session in the browser: `console.log(session.user.permissions)` in a client component.
2. Check the backend: `GET /api/users/current` returns the user with roles; `GET /api/roles/` returns role-permission mappings.
3. Ensure the user's roles are correctly assigned in `TB_User_Roles`.
4. Ensure `TB_Cfg_Role_Permission` has the permission row for that role.
5. Re-login after changing role/permission assignments — the JWT is baked at login time.
