---
title: Privacy
summary: What psst encrypts between devices, what the server sees, who gets which data and what psst does not do.
screens:
---
psst encrypts the content of your chats between devices and runs on its own server in the EU. The server does see metadata, though – psst is not an anonymous service. This page sums it up; the binding text is the [Privacy Policy](/privacy).

## What it does

- **End-to-end encryption** (only the participants' devices have the keys): messages, replies, edits, files, pictures, videos, voice and round video messages in direct chats and private groups, in channels created in psst and in community groups and channels, welcome messages, calls and walkie-talkie audio.
- **Encryption in transit** (TLS) for all communication with the server.
- **Key backup** (if you turn it on): the server stores your keys encrypted with a recovery key that only you have.

## Where to find it

- Whether a chat is encrypted is shown in its details (lock icon, encryption status).
- **Settings → Encryption:** key backup and the recovery key.
- A chat's privacy settings (disappearing messages, screen protection, forwarding ban) are in the chat details.
- Policy: [psst.pro/privacy](/privacy), terms: [psst.pro/terms](/terms).

## Turning it on and off

- New private chats and groups are encrypted automatically; there is nothing to turn on. Encryption cannot be turned off in a room.
- **Disappearing messages** (5 minutes, 1 hour, 1 day, 1 week): the server deletes messages when the time is up.
- **Screen protection:** Android blocks screenshots, iPhone hides the content while recording and in the app switcher, the desktop app blocks screenshots of the window; if a screenshot still succeeds, the others get a notice with the name. The web only shows a notice.
- **Forwarding and saving ban:** psst apps hide forwarding, copying and saving. Other Matrix apps ignore it, and it does not prevent screenshots.

## Who can use it

Encryption applies to everyone. Disappearing messages, screen protection and the forwarding ban are set by admins in groups, and by either person in a direct chat.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Encryption, key backup, screen protection (cover and notice), Face ID app lock. |
| Android | Encryption, key backup, screen protection (screenshots blocked), optional app lock with fingerprint or PIN. |
| Web | Encryption and key backup; screen protection only as a notice. |
| Desktop (Windows, macOS) | Encryption, key backup, screen protection (window screenshots blocked). |

## Limits

- **Public channels in the server's room directory** are unencrypted by default, so that new members see the history and server search works; the creator can turn encryption on. A channel created in psst with **New channel** is encrypted.
- **Disappearing messages** are deleted by the server and psst apps stop showing them. They are not yet deleted from the local database of some apps, and attachments in encrypted chats stay on the server.
- Screen protection cannot stop someone photographing the screen with another device.
- Whoever received a message keeps it; deleting your account does not remove messages from the recipients.

## Privacy: what is encrypted and what the server sees

**The server sees:**

- your account, account name, display name and profile picture;
- which rooms you are in, who you talk to and when, from which IP address and on which device (IP and device type for at most 28 days);
- the names, descriptions and pictures of rooms, groups, channels and communities, their members, invitations and permissions;
- the size and time of encrypted messages, read receipts, typing and reactions;
- for calls and the walkie-talkie, who is connected and when (and the LiveKit call server who transmits);
- the content of unencrypted public channels.

**The server does not see** the content of encrypted messages, attachments, calls or walkie-talkie audio. Nor does it see the custom names you give contacts or the content of Saved – both live in your encrypted private room. Folders sync through your account data, where the server sees their names, rules and room IDs, not messages.

**Third parties:**

- **Google (FCM), Apple (APNs)** and the browser's push service deliver notifications; they get only the event and room IDs, never the text or the sender.
- **hCaptcha** protects sign-up from bots and processes your IP address and browser data during sign-up.
- **Maps** (OpenStreetMap) go through the psst server; the map provider only sees the server's IP.

**What psst does not do:** no ads, analytics, tracking, crash reports or selling of data. Phone contacts are not uploaded. The member list cannot be browsed; people find you only by your exact account name.

**Where the data is:** a Hetzner server in a data centre in Helsinki (Finland, EU). Backups are encrypted. Operator: MACET, s.r.o., contact [psst@psst.pro](mailto:psst@psst.pro).
