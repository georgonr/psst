---
title: Calls
summary: Voice and video calls one-to-one and in groups, encrypted between devices, through psst's own call server.
screens: chat
---
psst does voice and video calls with one person and in groups. Calls go through psst's own call server (call.psst.pro), not through third-party services.

{{screens}}

## What it does

- **Voice and video calls** in a direct chat and in a group.
- **Group calls:** every member of the group can join.
- **Screen sharing** on the web and in the desktop app.
- Calls also work on networks that block UDP: the connection falls back to TCP or to TURN on port 443.
- **Incoming calls** ring like ordinary phone calls, even when the phone is locked (iPhone through CallKit, Android full screen).

## Where to find it

- The header of a chat or group has voice and video call icons.
- An ongoing group call shows in the chat; join it with **Join**.
- Ringing and permission settings: **Settings → Notifications & calls** (see [Notifications](/docs/en/notifications)).

## Turning it on and off

- Calls are always available; there is nothing to turn on.
- On your first call the app asks for microphone access, and for video also for camera access.
- If you do not want calls from a chat to ring, mute that chat's notifications.
- **Android:** for an incoming call to show on the whole locked screen, “full-screen notifications” must be allowed. psst tells you and opens the right system setting directly.

## Who can use it

Every participant of a direct chat and every member of a group. By default the psst server lets every member of a room join its call.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Yes, voice and video; incoming calls through CallKit. |
| Android | Yes, voice and video; incoming calls full screen even when the phone is locked. It cannot share its own screen, but it shows others' screen sharing. |
| Web | Yes, voice, video and screen sharing while the tab is open. |
| Desktop (Windows, macOS) | Yes, voice, video and screen sharing. |

## Limits

- **Android** has no screen sharing button (a limitation of the call component from the upstream Element project).
- **Android:** without the “full-screen notifications” permission, an incoming call on a locked phone shows only as a notification.
- **Web:** an incoming call rings only while psst is open in the browser; otherwise you get at most a notification without content.
- **iPhone:** a call between two people rings even when the app is closed and the phone is locked, from version 27.01.0 (build 16). The server then sends the iPhone Apple's system wake-up for calls (PushKit), which carries only the room, the caller's display name and whether it is a voice or video call – never message content. Group calls do not ring; they arrive as a notification. If the caller hangs up before you answer, the iPhone may keep ringing for a while (at most 45 seconds).
- You cannot connect to a [walkie-talkie](/docs/en/walkie-talkie) during a call.

## Privacy: what is encrypted and what the server sees

- Audio and video are **encrypted between devices** (every participant has their own keys) and in transit (DTLS-SRTP). Calls are not recorded.
- The call server (LiveKit at call.psst.pro) sees who joined a call, when and from which IP address, not the content.
- The psst server sees that a call is going on in a chat and who is in it (the call state in the room).

More: [Privacy](/docs/en/privacy).
