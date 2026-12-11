---
title: Notifications
summary: How psst delivers notifications for messages and calls, how to set them up and what Google and Apple see.
screens: settings
---
psst notifies you about new messages, mentions and calls. A notification only says that something arrived; the app fetches the text from the psst server and decrypts it on the device.

{{screens}}

## What it does

- Notifies you about a new message, a mention, an invitation and an incoming call.
- On Android and iPhone it shows the sender's name and the text, which the app decrypts itself on the phone.
- The **Notifications & calls** screen shows the real state of everything notifications need, and helps you turn on what is missing.

## Where to find it

- **Settings → Notifications & calls** (Android, iPhone, web and desktop).
- Notifications for one chat: chat details → **Notifications** (all messages, mentions only, mute). Mute a channel in its details → **Mute**.

## Turning it on and off

- On first start the app asks for permission to show notifications. If something is missing, the **Notifications & calls** screen opens by itself after installing and after every update, and asks for the missing items one after another.
- **Android** shows switches for: notifications allowed, pop-up, lock screen, full-screen calls, unrestricted battery, sound and vibration, call ringing, wake the screen, microphone and camera. **Turn on everything needed** goes through them in a row.
- All platforms have buttons for a test notification and a ringing test.
- To turn notifications off, switch them off in the system settings (the app opens them for you); mute single chats in their details.

## Who can use it

Every user on their own devices. Settings apply to the device where you change them; muting a chat applies to your whole account.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Yes, through Apple (APNs). Calls through CallKit. |
| Android | Yes, through Google (Firebase Cloud Messaging); without Google services through psst's own push ([Notifications without Google services](/docs/en/notifications-without-google)). On some phones (for example Samsung) you need to allow pop-ups, the lock screen and unrestricted battery. |
| Web | Yes, through Web Push, also with the tab in the background or closed, as long as the browser runs. Verified in Chrome; Firefox and Safari were not tested. |
| Desktop (Windows, macOS) | Yes, while the app runs (also when closed to the tray or in the Dock). There is no push without the app running. |

## Limits

- **Desktop** has no push of its own: if you quit the app completely, no notifications arrive.
- **Web** needs a running browser and notifications allowed for app.psst.pro.
- **Android:** if the system restricts the app in the background, notifications may be late. The **Notifications & calls** screen explains how to set the battery to **Unrestricted**.
- **Android 14 and later:** a full-screen incoming call needs the “full-screen notifications” permission; waking the screen for a message needs the “Turn screen on” permission.

## Privacy: what is encrypted and what the server sees

- The psst server sends the delivery service only **the event and room IDs and the unread count**, never the text or the sender, not even encrypted.
- Notifications are delivered on Android by **Google (FCM)**, on iPhone by **Apple (APNs)**, on the web by your browser's push service. These services see that your device got a notification from psst, and the device token.
- A web notification only says “psst – New message”, without content.
- psst uses no analytics and no other Google services apart from delivering notifications.

More: [Privacy](/docs/en/privacy).
