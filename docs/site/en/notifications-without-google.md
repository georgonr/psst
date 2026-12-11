---
title: Notifications without Google services (GrapheneOS)
summary: How psst delivers messages, calls and walkie-talkie calls on Android without Google services (for example GrapheneOS) through psst's own push server.
---
On a phone with Google services psst delivers notifications through Google (FCM). On a phone **without Google services** – for example GrapheneOS, LineageOS without microG, or a phone where you turned Google services off – they are delivered by **psst push**: the app keeps one encrypted connection to psst's own push server. You don't need to install anything else (no ntfy or other app).

## What it does

- Delivers notifications for new messages, mentions and invites, even when the phone is locked and the app is closed.
- An incoming call rings full-screen, just like with Google services.
- Wakes the walkie-talkie: when someone calls you on the walkie-talkie you get a **"… is calling you on the walkie-talkie"** notification.
- Verifying a new device works the same as with Google services.

## Where to find it

- **Settings → Notifications → Advanced settings → Notification delivery**: **Google (FCM)** or **psst push (without Google services)**.
- **Settings → Notifications → Troubleshoot notifications** – tests the connection to the push server and the registration on the psst server, and sends a test notification.
- A silent, persistent **"Notification connection"** notification in the shade is the connection to the push server.

## Turning it on and off

- Nothing to turn on: if the phone has no Google services, psst push is chosen automatically when you sign in or start the app. If it has them, Google (FCM) is used.
- You can switch by hand in **Settings → Notifications → Advanced settings → Notification delivery** (for example to use psst push on a phone with Google services).
- For reliable delivery set **Apps → psst → Battery → Unrestricted** in the system settings.
- To turn it off, disable psst notifications in the system settings; signing out also closes the connection.

## Who can use it

Every psst user on Android (the app from app.psst.pro/download and from Google Play). It isn't used on iPhone, web or desktop – there Apple, the browser or the running app deliver notifications.

## Platforms

| Platform | Status |
|---|---|
| Android without Google services (GrapheneOS etc.) | Yes, psst push (chosen automatically). Tested on a Pixel 8 with GrapheneOS. |
| Android with Google services | Google (FCM) automatically; psst push can be turned on by hand. |
| iPhone, web, desktop | No (not needed). |

## Limits

- The app keeps a permanent connection, so a silent "Notification connection" notification stays in the shade; battery use is small but a bit higher than with FCM.
- If the system restricts the app in the background (battery "Optimised" or "Restricted"), notifications may be delayed.
- Without internet no notifications arrive; once you're back online, those from the last 24 hours are delivered.
- After a walkie-talkie wake you connect by tapping the notification – Android doesn't let a background app turn on the microphone without your action.

## Privacy: what is encrypted and what the server sees

- The psst push server runs on the same psst server in the EU as the rest of the service. Neither Google nor any other third party is in the path.
- The server gets the same data Google gets with FCM: **event and room identifiers, the unread count, a random device identifier (topic) and the time**. It never sees message text, names or the sender; for a call or walkie-talkie invite it sees the room ID and the caller's Matrix ID.
- Notifications wait on the server for at most 24 hours (in case the phone is offline). The connection is encrypted (HTTPS); the server sees the phone's IP address as with any connection.
- Only a device that knows the random topic can receive its notifications; only the psst server can send to it.

More: [Notifications](/docs/en/notifications), [Privacy](/docs/en/privacy).
