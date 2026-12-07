---
title: Round videos
summary: A short video message in a circle from the front camera, at most 60 seconds, encrypted like any attachment.
screens: chat
---
A round video message is a short video from the front camera that shows in a circle in the chat and plays right in the bubble.

{{screens}}

## What it does

- Record a video of at most **60 seconds** and send it as a round video message.
- A received round video plays right in the round bubble: tap to play or pause, the ring shows the progress. Only one plays at a time.
- The video is scaled down to a small square format (384 × 384) so it sends quickly.

## Where to find it

- In a chat, in the attachment menu (the **+** button) → **Round video**.
- On the web and in the desktop app, in the attachment menu next to the message field.

## Turning it on and off

There is nothing to turn on. The first time you record, the app asks for camera and microphone access. You can cancel a recording before sending it.

## Who can use it

Anyone who may post in the chat. In a channel where only admins post, only admins.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Recording and playback; front camera. |
| Android | Recording and playback in the bubble; front camera (the back camera if there is none). |
| Web | Playback in every browser. Recording from a webcam in Chrome, Edge and Safari 14.1 or later. In Firefox recording is turned off, with an explanation. |
| Desktop (Windows, macOS) | Recording and playback. |

## Limits

- At most 60 seconds per video.
- **Firefox** can only record WebM, which iPhones cannot play, so recording is turned off there.
- Older psst versions and other Matrix apps show a round video as an ordinary video.

## Privacy: what is encrypted and what the server sees

- In an encrypted chat the video is end-to-end encrypted like any attachment; the server only sees an encrypted file, its size and when it was sent.
- In an unencrypted public channel the server sees the video itself too.

More: [Privacy](/docs/en/privacy).
