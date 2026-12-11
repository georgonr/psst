---
title: Walkie-talkie
summary: A voice channel like a walkie-talkie – hold the button and everyone connected hears you right away; audio is end-to-end encrypted; on iPhone every transmission is saved in the chat as an encrypted voice message.
screens: walkie-list, walkie-room, walkie-create, walkie-enable
---
A walkie-talkie is a voice channel: hold the button and talk, the others hear you right away. Audio is end-to-end encrypted. Only one person can talk at a time. On iPhone (from 27.01.0 b15) every transmission is saved in the room's text chat as an encrypted voice message, so people who were not connected can play it later.

{{screens}}

## What it does

- While you hold **Hold to talk**, everyone connected hears you live. When you let go, the transmission ends.
- Only one person can talk at a time. If you press the button while someone else is talking, you hear a short busy tone and see **… is talking** with their name.
- A short tone marks the start and end of each transmission, for you and for the others.
- One transmission lasts at most 60 seconds, then it ends on its own.
- The walkie-talkie is a feature of its own with its own tab. It can be a walkie-talkie with one contact, a room with several people, a room for a whole community, or a walkie-talkie turned on in an existing group or channel.

## Where to find it

### The Walkie-talkie tab

- **iPhone:** the **Walkie-talkie** tab in the bottom bar (Chats · Channels · Walkie-talkie · LoRa), with **+ New walkie-talkie** at the top; also **+** in the chat list → **New walkie-talkie**.
- **Android:** the **Walkie-talkie** tab in the bottom bar, next to Chats.
- **Web and desktop:** the **Walkie-talkie** item in the left panel (where Home and the communities are).

The tab lists all your walkie-talkies. Each row shows:

- the name and picture;
- who is connected, for example **Connected: Ana, Ben**, or **Nobody is connected**;
- **Ana is talking** (highlighted) while someone transmits;
- a dot if you are connected.

Walkie-talkies you are connected to come first, then those where someone else is connected, then the rest by last activity. Invitations to a new walkie-talkie are listed too, with Accept and Decline. For a walkie-talkie you have never connected to, you only see **Connect**, without a status.

### A new walkie-talkie

Tap **+ New walkie-talkie** and choose:

- **With one contact** – pick one person. If you already have a walkie-talkie with them, that one opens; no new one is created.
- **Room with several people** – pick several people and enter a name (“Walkie-talkie” is suggested).
- **For a community** – pick a community, then:
  - **New room for the whole community** – enter a name; community members join with one tap;
  - **Turn on in an existing group or channel** – pick one of the community's groups or channels.

With **For a community**, only communities where you are an admin are offered.

After it is created, the walkie-talkie screen opens.

### The walkie-talkie screen

- **Top:** the name with ▾ to switch to another walkie-talkie, and **Chat**, which opens the text chat of the same room.
- **Middle:** the big round **Hold to talk** button and a status line:
  - **Free** – nobody is talking;
  - **Ana is talking** – someone else is talking;
  - **You are talking** – you are transmitting;
  - **Not connected** with a **Connect** button – you are not connected yet.
- Below it, the list of people who are connected; the one talking is highlighted.
- **Bottom:** **Disconnect**.
- Admins also get a link to the settings, where they can turn the walkie-talkie off.

On the web and in the desktop app you can also hold the **Space bar** anywhere on this screen, unless you are typing in a text field.

### From a contact's profile

A contact's profile (direct chat details or member details) has a **Walkie-talkie** button. It opens your walkie-talkie with that person, or creates it if there is none yet.

### In a group or channel

The header of a group or channel has a walkie-talkie icon:

- if the walkie-talkie is on, the icon opens the walkie-talkie screen;
- if it is off and you are an admin, it opens a short explanation and **Turn on walkie-talkie**;
- if it is off and you are not an admin, there is no icon.

In a direct chat the icon appears only when the walkie-talkie is on; otherwise use the button in the contact's profile.

## Turning it on and off

- **Connect:** on the walkie-talkie screen tap **Connect**. Your microphone stays muted until you hold the button. The first time, the app asks for microphone access.
- **Disconnect:** tap **Disconnect**. You stay a member of the walkie-talkie, so it stays in your list and you can still see who is connected.
- **Turning it on in a group or channel:** the walkie-talkie icon in the header → **Turn on walkie-talkie**, or the group settings → **Voice & Video** → **Walkie-talkie**. The switch is no longer under Security & Privacy.
- **Turning it off:** the same switch under **Voice & Video**. Anyone connected is disconnected.

## Who can use it

- Every member of a room with the walkie-talkie on can connect and talk.
- Only an admin (or moderator) can turn the walkie-talkie on or off in a group or channel.
- Only a community admin can create a walkie-talkie for a community.
- Anyone can create a walkie-talkie with one contact or a room with several people.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Yes. Uses Apple's PushToTalk: the system Talk button and the lock screen show the walkie-talkie and who is talking. From 27.01.0 b16 the audio is native (no web layer) and the walkie-talkie stays connected when the phone is locked or the app is closed, until you tap **Disconnect**. |
| Android | Yes. While you are connected it runs in the background and with the screen locked, with an ongoing notification “Walkie-talkie active – <room>” with **Talk** and **Disconnect** buttons. |
| Web | Yes, only while the window or tab is open. Talk with the button or the Space bar. |
| Desktop (Windows, macOS) | Yes, same as the web: only while the app window is open. |

## Limits

- Only one person can talk at a time, for at most 60 seconds in one go.
- You cannot connect to a walkie-talkie during a call.
- **Web and desktop:** when you close the window or tab, you are disconnected and hear nothing.
- **iPhone:** when someone starts talking while your iPhone is locked or the app is closed, the system wakes it and the voice plays. The first moment of a transmission can be lost while waking (connecting takes a few seconds); the whole transmission is in the chat as a voice message.
- **Invitation:** when someone starts talking in a walkie-talkie you have not joined on your iPhone, you get the notification **“X is calling you on the walkie-talkie”** with a **Join** button (at most once every 10 minutes). Once joined, you stay joined. Not yet on Android and web.
- **Unverified device in your account:** on iPhone the walkie-talkie keeps working and a notice appears under the button; tap it to see the list of devices with **Verify** and **Sign out**. On Android and web transmitting fails with an explanation until you verify or sign out the device.
- **iPhone – Diagnostics:** long-press the status line (or ⓘ next to Disconnect) to see the microphone state, the sent and received audio level, the connection and the encryption keys; the text can be copied and sent to support. It also has **Fallback mode (web layer)** in case native audio does not work.
- **Android:** while you are connected, a service with a notification runs; on phones with strict battery saving the system may restrict the app (see [Notifications](/docs/en/notifications)).
- Older psst versions (26.12) and other Matrix apps show a walkie-talkie as an ordinary encrypted chat; they cannot talk in it.

## Privacy: what is encrypted and what the server sees

- **Audio** is end-to-end encrypted, the same as calls (MatrixRTC and our LiveKit server at call.psst.pro). On iPhone (from 27.01.0 b15) every transmission is saved in the chat as an encrypted voice message (end-to-end like other messages, with a walkie-talkie icon); the server sees only metadata. Android, web and desktop do not save transmissions yet.
- The events that say who takes and releases the floor: iPhone (from b15) also sends them unencrypted, so that an unverified device cannot block the walkie-talkie; they contain only "take/release" and a sequence number. Android, web and desktop send them encrypted.
- **The server sees:**
  - that a room has a walkie-talkie;
  - the hidden walkie-talkie room and its members, who is connected and when;
  - when someone takes and releases the floor, and who (time and sender, for the unencrypted iPhone events also "take/release", and the iPhone wake requests);
  - for saved transmissions the same metadata as for a voice message (sender, time, size), not the content;
  - on iPhone, the system PushToTalk token for each walkie-talkie the phone is connected to.
- **The call server (LiveKit)** sees who transmits audio and when, not what is said.
- The iPhone wake notification carries no content, only that someone started talking.

More about privacy: [Privacy](/docs/en/privacy) and the [Privacy Policy](/privacy).
