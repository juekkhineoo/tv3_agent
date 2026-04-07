# TeleVisit 3 — Troubleshooting

## Login Issues

### Cannot log in — "Invalid username or password"

- Double-check your username and password (passwords are case-sensitive).
- Confirm the Caps Lock key is not on.
- Ask your administrator to reset your password if you believe the credentials are correct.

### Cannot log in — account appears to work but access is denied

- Your account may be set to Inactive. Contact your administrator.
- The system may be experiencing an outage. Check with your IT team.

### Redirected back to login page immediately after signing in

- Your session cookie may be blocked by browser settings. Try a different browser or disable any cookie-blocking extensions.
- Clear your browser cookies and cache, then try again.
- Contact your IT team if the issue persists — it may indicate a server configuration problem.

### Logged in but cannot see expected pages or menu items

- Your role may not include the permissions for those pages.
- Log out and log back in — permissions are loaded at login time. A recent role change will not take effect until you re-authenticate.
- Ask your administrator to verify your role and permission assignments.

---

## Live Monitoring Issues

### Live Monitoring page is empty / no calls showing

- There may genuinely be no active calls at this time. Wait for the next automatic refresh (every 10 seconds).
- If calls are known to be active but not appearing, the backend scheduling service may be experiencing issues. Contact your IT team.

### Live stream player shows a spinning loader and never loads

1. Wait up to 10 seconds for the stream to initialise.
2. Close the player and click the row again to retry.
3. If it consistently fails to load, the VideoEngineManager service may not be running. Contact your IT team.
4. Verify with your IT team that the MediaMTX streaming server is online.

### Live stream shows black video

- The call may be in progress but the codec hardware is not sending video. Check that the room's codec is powered on.
- The Java Streaming Proxy service may not be running. Contact your IT team.

### Live stream loads but has no audio

- Check your computer's volume and speaker settings.
- Your role may only have the ViewLiveNoAudio permission, which mutes the stream by default. Contact your administrator if you need audio access.

### Live stream disconnects repeatedly

- Network instability between your browser and the streaming server. Check your network connection.
- The stream will retry automatically. If it keeps failing, contact your IT team.

---

## Playback Issues

### No recordings found for a date range I know had visits

- Ensure the date range covers the correct dates (check time zone if applicable).
- The recording service may have been offline during that period — check the Downtime Report.
- Not all visit types may be configured for recording. Ask your administrator about your facility's recording policy.

### Playback video stutters or freezes

- This is usually a slow network connection. Try reducing the video quality if that option is available.
- Large recording files may take time to start streaming. Wait a moment and check again.
- Try a different browser (Chrome or Edge are recommended).

### Download button is not visible

- Your role does not include the Download permission. Contact your administrator.

---

## Reporting Issues

### Report takes a long time to load

- Very wide date ranges can result in large result sets. Try narrowing the date range.
- The server may be under heavy load. Try again after a few minutes.

### Report shows data for unexpected institutions

- Check that your account's institution access is configured correctly. Contact your administrator.

---

## User and Role Management Issues

### User cannot see a page after being assigned a role

- The user must log out and log back in for role changes to take effect.
- Confirm the role has the correct permissions enabled on the Role Permissions page.

### Cannot delete a role

- Roles assigned to one or more users cannot be deleted. Remove the role from all users first.

---

## When to Contact IT

Contact your IT team or system administrator if:

- Multiple users are experiencing the same issue simultaneously.
- The login page itself does not load.
- Live Monitoring or Playback pages return an error message (not just empty results).
- You suspect a service (scheduler, streaming, recording) is down.
- You see an unexpected error message with technical details.

When contacting IT, provide:
- Your username
- The time the issue occurred
- The exact page or feature where the problem occurred
- Any error messages shown on screen
