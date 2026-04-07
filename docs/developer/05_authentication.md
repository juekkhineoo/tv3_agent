# TeleVisit 3 — Authentication

## Overview

TeleVisit 3 uses **NextAuth.js v4** with a Credentials provider. When a user logs in, NextAuth calls the backend OAuth `/token` endpoint, then fetches the user's roles and permissions and embeds them in the JWT session. All subsequent frontend requests carry that session token.

---

## Auth Flow

```
1. User submits login form (username + password)
   ↓
2. NextAuth Credentials provider calls:
   POST {BACKEND_API_URL}/token
   (grant_type=password, username, password, client_id)
   ↓
3. Backend returns OAuth accessToken
   ↓
4. NextAuth callbacks.jwt fetches:
   GET {BACKEND_API_URL}/api/users/current  (with Bearer accessToken)
   GET {BACKEND_API_URL}/api/roles/         (with Bearer accessToken)
   ↓
5. Aggregates all permissions from all user roles (deduplicated)
   ↓
6. Stores in encrypted JWT cookie:
   { id, name, email, role, roleIds[], permissions[], institutionIds[],
     accessToken, accessTokenExpires }
   ↓
7. Session available via useSession() (client) or getServerSession() (server)
```

---

## JWT Session Fields

| Field | Type | Description |
|---|---|---|
| `id` | string | User ID |
| `name` | string | Display name |
| `email` | string | Email address |
| `role` | string | Primary role name (first role) |
| `roleIds` | string[] | All role IDs assigned to the user |
| `permissions` | string[] | All permissions aggregated across all roles |
| `institutionIds` | string[] | Institution IDs the user has access to |
| `accessToken` | string | Backend OAuth Bearer token |
| `accessTokenExpires` | number | Token expiry timestamp |

---

## Configuration

### `lib/auth/auth-options.ts`

```typescript
export const authOptions: NextAuthOptions = {
  providers: [
    CredentialsProvider({
      name: "Credentials",
      credentials: { username: {}, password: {} },
      async authorize(credentials) {
        // 1. POST /token to backend
        // 2. GET /api/users/current
        // 3. Return user object or null
      },
    }),
  ],
  callbacks: {
    async jwt({ token, user }) {
      // Merge user data into JWT on first sign-in
      // Fetch roles and aggregate permissions
    },
    async session({ session, token }) {
      // Expose token fields to session
    },
  },
  session: { strategy: "jwt" },
  pages: { signIn: "/auth/signin" },
};
```

### `app/api/auth/[...nextauth]/route.ts`

```typescript
import NextAuth from "next-auth";
import { authOptions } from "@/lib/auth/auth-options";

const handler = NextAuth(authOptions);
export { handler as GET, handler as POST };
```

---

## Middleware (Route Protection)

`middleware.ts` at the project root uses NextAuth's `withAuth` middleware:

```typescript
export { default } from "next-auth/middleware";

export const config = {
  matcher: [
    "/dashboard/:path*",
    "/monitoring/:path*",
    "/playback/:path*",
    "/users/:path*",
    "/roles/:path*",
    "/reports/:path*",
    // ...all protected routes
  ],
};
```

Unauthenticated requests to protected routes are redirected to `/auth/signin`.

---

## Server-Side Session Access

In Server Components or API routes:

```typescript
import { getServerSession } from "next-auth";
import { authOptions } from "@/lib/auth/auth-options";

const session = await getServerSession(authOptions);
if (!session) redirect("/auth/signin");

// Access fields:
session.user.id
session.user.permissions   // string[]
session.user.accessToken   // backend Bearer token
```

---

## Client-Side Session Access

```typescript
"use client";
import { useSession } from "next-auth/react";

const { data: session, status } = useSession();
// status: "loading" | "authenticated" | "unauthenticated"

if (status === "authenticated") {
  console.log(session.user.permissions);
}
```

---

## Accessing the Backend Token

The backend Bearer token is available in the session and is automatically attached by `serverApi`:

```typescript
// lib/api/server-api.ts
const session = await getServerSession(authOptions);
const token = session?.user?.accessToken;

fetch(url, {
  headers: { Authorization: `Bearer ${token}` },
});
```

For Next.js API routes, the `withAuth` wrapper handles token attachment automatically.

---

## Sign In Page

Located at `app/auth/signin/page.tsx`. Standard email/password form that calls `signIn("credentials", { username, password, redirect: false })` from NextAuth.

---

## Token Expiry

- `accessTokenExpires` is stored in the JWT.
- If the backend token expires, the user will receive 401 responses. There is no automatic refresh; the user must log out and back in.
- NextAuth session expiry is separate and controlled by `NEXTAUTH_SECRET` and NextAuth's default session duration (30 days by default).

---

## Common Issues

| Issue | Cause | Fix |
|---|---|---|
| Redirect loop to `/auth/signin` | `NEXTAUTH_SECRET` mismatch or missing | Set correct `NEXTAUTH_SECRET` in `.env` |
| 401 errors on API calls | Backend token expired | User must re-login |
| Session not loading | `NEXTAUTH_URL` not set | Set `NEXTAUTH_URL` to the app's full base URL |
| Login succeeds but permissions empty | `/api/roles/` or `/api/users/current` unreachable | Check `BACKEND_API_URL` and backend health |
