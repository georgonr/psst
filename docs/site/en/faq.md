---
title: FAQ
summary: Short answers to the most common questions about accounts, encryption, notifications, the walkie-talkie and the psst apps.
screens:
---
Short answers to the most common questions. Details are on the individual topic pages.

## What is psst?

A messenger for messages, calls and walkie-talkie for iPhone, Android, Windows, macOS and the web. It is built on the open Matrix protocol and runs on its own server, psst.pro, in the EU. The operator is MACET, s.r.o.

## Who can create an account?

Anyone aged 18 or over. In the app or at [app.psst.pro](https://app.psst.pro/) choose **Create account**, pick an account name and password, pass the hCaptcha check and confirm your age and the [Terms](/terms). See [Account and sign-in](/docs/en/account).

## Why can't I find someone by name?

The member list cannot be browsed or searched by part of a name. You start a chat by entering the **exact account name**, for example `jana` or `@jana:psst.pro`. The other person receives a chat request.

## I signed in on a new device and don't see my old messages. What now?

Confirm the new device with another signed-in device or with your recovery key. Then the older encrypted messages are decrypted. See [Device verification and key backup](/docs/en/verification).

## I lost my recovery key. Can it be recovered?

No. Only you have the key; the operator does not know it. If you have another signed-in device, create a new key in the encryption settings. If you have none, you can reset your identity, but you will not be able to read older encrypted messages.

## Is psst anonymous?

No. The server cannot read the content of encrypted chats, but it sees metadata: who you are, which rooms you are in, who you talk to and when, and from which IP address. See [Privacy](/docs/en/privacy).

## What does the server see?

Metadata (accounts, memberships, times, IP addresses, room and community names) and the content of unencrypted public channels. It does not see the content of encrypted messages, attachments, calls or walkie-talkie audio. Details: [Privacy](/docs/en/privacy) and the [Privacy Policy](/privacy).

## Why is a public channel not encrypted?

Public channels in the server's room directory are unencrypted by default, so that new members see the history and server search works. The creator can turn encryption on. A channel created in psst with **New channel** is encrypted. See [Channels and comments](/docs/en/channels).

## What is the walkie-talkie?

A voice channel: hold **Hold to talk** and everyone connected hears you right away. Only one person can talk at a time. It is on the **Walkie-talkie** tab. See [Walkie-talkie](/docs/en/walkie-talkie).

## Does the walkie-talkie work on the web with the window closed?

No. On the web and in the desktop app the walkie-talkie works only while the window or tab is open. On Android it keeps running in the background and with the screen locked while you are connected.

## What do I see on a locked iPhone with the walkie-talkie?

psst uses Apple's PushToTalk: the lock screen shows the walkie-talkie you are connected to, who is talking, and the system Talk button. Whether audio also plays in the background has not been verified on a device yet; if iOS stops it, the walkie-talkie works only while the app is open.

## I'm not getting notifications. What should I check?

Open **Settings → Notifications & calls**. The screen shows what is missing (for example pop-ups, the lock screen or unrestricted battery on Android), and **Turn on everything needed** switches it on. Then send a test notification. See [Notifications](/docs/en/notifications).

## Why is the app only in Slovak and English?

psst has its texts only in these two languages. With any other system language you get English, so translations are not mixed.

## How do I report a message or block someone?

To report a message, touch and hold it → **Report**. To report a room, open its details → **Report room**. To block a user, open their profile → **Block**. Reports are usually handled within 24 hours.

## How do I delete my account?

In the app through account management, on the web on the account page, or by e-mail without signing in. Steps and what is deleted: [psst.pro/delete-account](/delete-account).

## Where can I download the app?

iPhone from the App Store, Android from Google Play or as an APK, Windows and macOS at [app.psst.pro/download](https://app.psst.pro/download/), the web at [app.psst.pro](https://app.psst.pro/). See [Installation and updates](/docs/en/install).

## Does psst work without internet?

Ordinary messages need internet. With a psstCore device (MeshCore protocol) you can send short messages over LoRa without a network (iPhone and Android). See [LoRa](/docs/en/lora).

## Will psst have an API and bots?

We are preparing it for version 27.02: your own bots with an API key that you add to chosen rooms and walkie-talkies. It is not available yet; details will come with the release.

## How do I contact you?

By e-mail at [psst@psst.pro](mailto:psst@psst.pro). We usually reply within 2 working days. See also [Help and contact](/support).
