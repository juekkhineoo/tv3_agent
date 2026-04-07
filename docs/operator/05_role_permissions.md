# TeleVisit 3 — Role and Permission Management

## Overview

Roles define what a user can do in TeleVisit 3. Each role is assigned a set of permissions. Users are then assigned one or more roles. This page covers how to manage roles and their permissions.

**Required permission:** `ManageUser`

---

## Opening Role Permissions

Go to **System Setup** in the top navigation bar, then click **User Role Permissions**.

---

## Understanding Roles and Permissions

### Roles

A role is a named group of permissions (e.g., "Visit Operator 1", "Administrator"). Roles are assigned to users. A user with multiple roles receives all permissions from all their roles combined.

### Permissions

Permissions are specific capabilities within the system:

| Permission | What It Allows |
|---|---|
| **ViewLive** | View the Live Monitoring page and watch live streams with audio |
| **ViewLiveNoAudio** | View live streams, but without audio |
| **Playback** | View and play recorded sessions |
| **Download** | Download recording files to your computer |
| **ControlSession** | Hang up, intervene in, or mute active calls |
| **UpdateSessionParams** | Modify session settings during an active call |
| **ManageUser** | Create, edit, and deactivate user accounts |
| **ManageRoom** | Configure rooms, codecs, and hardware |
| **ManageAddressBook** | Manage inmate and visitor contact records |
| **OverrideRecordingPolicy** | Override the system recording policy for individual sessions |

---

## Viewing Roles

The Role Permissions page shows a list of all roles in the system. For each role, you can see which permissions are currently enabled.

---

## Creating a New Role

1. Click **Add Role** or **New Role** at the top of the list.
2. Enter a **Role Name** and optional description.
3. Select the permissions to assign to this role by checking the appropriate boxes.
4. Click **Save**.

The new role will be immediately available for assignment to users.

---

## Editing an Existing Role

1. Find the role in the list.
2. Click the **Edit** button on its row.
3. Update the role name or change the permission checkboxes.
4. Click **Save**.

Changes take effect for users on their next login. Users currently logged in will retain their previous permissions until they log out and back in.

---

## Deleting a Role

Roles that are currently assigned to one or more users cannot be deleted. You must first remove the role from all users before deleting it.

To delete a role with no users assigned:
1. Find the role in the list.
2. Click **Delete**.
3. Confirm the action.

---

## Built-in Default Roles

The system comes with the following default roles. These can be edited to suit your facility's requirements.

| Role | Default Permissions |
|---|---|
| Administrator | All permissions enabled |
| Visit Manager | ManageUser, ManageRoom, ManageAddressBook, ViewLive, Playback, Download |
| Visit Operator 1 | ControlSession, UpdateSessionParams, ViewLive, Playback |
| Visit Operator 2 | ViewLive, Playback |
| Visit Supervisor | ViewLiveNoAudio, Playback |

---

## Recommended Configuration

- Give only Administrators the **ManageUser** and **ManageRoom** permissions to limit access to system configuration.
- Assign **ViewLive** only to staff who need to watch live calls. Use **ViewLiveNoAudio** for supervisory oversight roles.
- Restrict **Download** to staff with a documented need to export recordings.
- Assign **ControlSession** only to operators who are authorised to intervene in or terminate calls.

---

## Applying Role Changes

After changing a role's permissions:
1. Notify affected users that they need to log out and back in.
2. Their updated permissions will be loaded during the next login.

If a user reports that their permissions have not updated, confirm they have logged out and signed in again with the same account.
