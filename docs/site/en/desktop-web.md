---
title: Desktop and web
summary: psst in the browser at app.psst.pro and as an app for Windows and macOS – what works the same as on the phone and what differs.
screens: list
---
You can use psst in the browser at [app.psst.pro](https://app.psst.pro/) and in the desktop app for Windows and macOS. It is the same account and the same chats as on your phone.

{{screens}}

## What it does

- Chats, groups, channels, communities, threads and topics, calls and screen sharing.
- Round videos, voice messages (including trimming), checklists, Saved, folders and scheduled messages.
- [Walkie-talkie](/docs/en/walkie-talkie) – with the button or by holding the Space bar.
- Message search, also in encrypted chats.
- Signing in a new phone with a QR code (**Link new device**).

## Where to find it

- **Web:** [app.psst.pro](https://app.psst.pro/) in Chrome, Edge, Firefox or Safari.
- **Desktop:** the installers for Windows (MSI and EXE) and macOS (DMG) are at [app.psst.pro/download](https://app.psst.pro/download/). See [Installation and updates](/docs/en/install).
- Navigation: the left panel with Home, communities and the walkie-talkie, and the chat list next to it.

## Turning it on and off

- Sign in with your account name and password on the psst sign-in page. Then confirm the new device with another device or your recovery key (see [Device verification and key backup](/docs/en/verification)).
- Sign out: **Settings → Account → Remove this device**.
- The desktop app can keep running in the tray after you close the window and start when you log in to the computer; set this in **Settings → Notifications & calls**.

## Who can use it

Anyone with a psst account. The web needs no installation.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Use the app from the App Store. |
| Android | Use the app from Google Play or the APK. |
| Web | Yes, app.psst.pro. |
| Desktop (Windows, macOS) | Yes. macOS: signed and notarized app (Intel and Apple silicon). Windows: the installer is not code-signed yet, so Windows may show a warning when installing. |

## Limits

- The **walkie-talkie** works only while the window or tab is open.
- **Scheduled messages in encrypted chats** wait in the browser or app and are sent only while psst is open. The web and desktop do not send them in the background; the app tells you so. In unencrypted chats the server sends them.
- **Notifications:** the web through Web Push while the browser runs; the desktop only while the app runs (see [Notifications](/docs/en/notifications)).
- **Round videos** cannot be recorded in Firefox, only played.
- **Desktop updates** are not installed automatically: after starting and once a day the app checks for a new version and notifies you with a link to the download page.
- LoRa is not available on the web or desktop.
- Screen protection: the desktop app blocks screenshots of the window during a protected chat; the web cannot, it only shows a notice.

## Privacy: what is encrypted and what the server sees

- Encryption keys and your sign-in are stored in the browser or in the app on your computer.
- **Search:** the index is only in your browser (IndexedDB); every entry is encrypted (AES-GCM) with a key that cannot be exported from the browser. It is deleted when you sign out. The desktop app has its own encrypted index.
- The server sees the same as with a phone: metadata, not the content of encrypted messages. See [Privacy](/docs/en/privacy).
- The site uses no advertising or analytics cookies.
