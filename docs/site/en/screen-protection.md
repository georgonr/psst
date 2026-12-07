---
title: Screen protection and forwarding ban
summary: Screen protection makes screenshots and recordings of a chat harder; the forwarding ban hides forwarding, copying, saving and sharing of messages.
screens: chat
---
Two chat settings for sensitive conversations: **Screen protection** makes capturing the screen harder, and **No forwarding or saving** hides, in psst apps, the ways of getting messages out of the chat. Neither is perfect protection – see Limits.

## What it does

**Screen protection**

- **Android:** blocks screenshots and screen recording in the chat; if a screenshot still succeeds (Android 14+), the others are notified.
- **iPhone:** screenshots cannot be blocked. The app hides the chat while the screen is recorded or mirrored and in the app switcher; when someone takes a screenshot, the others in the chat get the message “📸 … took a screenshot”.
- **Desktop:** psst prevents capturing the window where the system allows it.
- **Web:** nothing can be blocked; the web app only states truthfully that protection is on.

**No forwarding or saving**

- Hides **Forward**, **Share**, **Copy**, **Save** and media download in the chat for all members. The message menu shows “Forwarding, copying and saving are turned off in this chat.”
- It also blocks forwarding posts from a [channel](/docs/en/channels).

## Where to find it

{{screens}}

Chat details (tap the name in the header) → the chat's privacy settings → **Screen protection** and **No forwarding or saving**. A line in the chat announces the change, for example “Ana turned on screen protection”.

## Turning it on and off

Both settings are off by default and are turned on with a switch. They apply to the whole chat, so to all members at once.

## Who can use it

- **Screen protection:** in a direct chat both people; in a group or channel those allowed to change room settings (admins).
- **Forwarding ban:** only the chat's admins.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Hides the chat during recording and mirroring, screenshot notice; forwarding ban. |
| Android | Blocks screenshots and recording; forwarding ban. |
| Web | Screen protection only as a notice; forwarding ban yes. |
| Desktop (Windows, macOS) | Window protected from capture where the system allows it; forwarding ban. |

## Limits

- Nothing can stop someone photographing the screen with another device.
- The forwarding ban only works in psst apps. Other Matrix apps ignore it.
- Messages someone saved or copied before it was turned on stay as they are.
- A screenshot notice is sent only where the system tells the app about it (iPhone, Android 14+).

## Privacy: what is encrypted and what the server sees

- Both settings are stored in the chat's state, which the server sees (on/off and who changed it).
- The screenshot notice is an ordinary chat message; in an encrypted chat it is end-to-end encrypted.
- Message content stays encrypted regardless of these settings.
