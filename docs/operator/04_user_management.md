# TeleVisit 3 — User Management

## Overview

The User Management page allows administrators to create, edit, and deactivate operator accounts in TeleVisit 3.

**Required permission:** `ManageUser`

---

## Opening User Management

Go to **System Setup** in the top navigation bar, then click **Televisit System Users**.

---

## The Users List

The users list shows all operator accounts in the system.

| Column | Description |
|---|---|
| **Username** | The login name for this account |
| **First Name / Last Name** | The user's display name |
| **Email** | The user's email address |
| **Role(s)** | The roles assigned to this user |
| **Status** | Active or Inactive |
| **Actions** | Edit or Deactivate buttons |

You can sort the list by clicking on any column header.

---

## Creating a New User

1. Click the **Add User** or **New User** button at the top of the list.
2. Fill in the required fields:
   - **Username** — must be unique, no spaces
   - **First Name** and **Last Name**
   - **Email** address
   - **Password** — must meet the system's password requirements
   - **Role(s)** — select one or more roles from the dropdown list
   - **Institution(s)** — select which facilities this user can access
3. Click **Save** to create the account.

The new user will be able to log in immediately with the credentials you set.

---

## Editing an Existing User

1. Find the user in the list.
2. Click the **Edit** button on their row.
3. Update the fields as needed. You can change:
   - First name, last name, email
   - Role assignments
   - Institution access
   - Password (leave blank to keep the current password)
4. Click **Save** to apply the changes.

The user will see updated permissions on their next login.

---

## Deactivating a User

To prevent a user from logging in without deleting their account:

1. Find the user in the list.
2. Click the **Deactivate** button on their row.
3. Confirm the action when prompted.

The user will no longer be able to log in. Their activity history and records are preserved. You can reactivate them later by editing the account and setting Status to Active.

---

## Assigning Roles

Each user must have at least one role. Roles determine what pages and features the user can access.

| Role | Key Capabilities |
|---|---|
| Administrator | Full access |
| Visit Manager | Manage users, rooms, view live, playback, reports |
| Visit Operator 1 | Control sessions, view live, playback |
| Visit Operator 2 | View live, playback |
| Visit Supervisor | View live (no audio), playback |

A user with multiple roles receives all permissions from all assigned roles combined.

To manage which permissions each role has, see the **Role Permissions** page.

---

## Assigning Institution Access

Each user can be restricted to one or more institutions (facilities). They will only see data for the institutions they are assigned to.

Set institution access when creating or editing the user by selecting from the **Institutions** dropdown.

---

## Password Requirements

Passwords must meet the system's minimum security requirements (minimum length, complexity). If a password does not meet requirements, the form will display an error message indicating what needs to change.

---

## Common Issues

**User cannot log in after being created:**
- Verify the account is set to Active.
- Confirm the username and password were entered correctly.
- Check that at least one role is assigned.

**User can log in but cannot see certain pages:**
- Review the role(s) assigned to the user.
- Ensure the role has the required permissions (see Role Permissions guide).
- The user may need to log out and log back in after a role change.
