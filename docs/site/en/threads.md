---
title: Threads and topics
summary: Threads keep replies to one message together; topics show a group's threads as tabs above the messages.
screens: threads
---
Threads keep replies to one message together so the main chat stays tidy. Topics are a group's threads shown as tabs above the messages – much like topics in a forum.

## What it does

- **Thread:** the replies to one message are shown separately, not in the main chat. Under the message in the main chat you see the reply count.
- **Thread list:** all threads of a chat in one place.
- **Topics:** in a group with topics turned on there are tabs above the messages – first **All**, then the individual topics. **New topic** creates a thread whose first message is “📌 Name”. A topic can be renamed, closed and reopened; closed topics are hidden under a separate “closed” entry.
- Comments in [channels](/docs/en/channels) are threads too.

## Where to find it

{{screens}}

- Start a thread from a message's menu → **Reply in thread**.
- Open the thread list with the **Threads** icon in the chat header.
- Topics: tabs above the group's messages, if an admin has turned them on.

## Turning it on and off

Threads are always on. Topics are turned on and off by a group admin in the group settings with **Show topics as tabs**; they are off by default. Turning them off deletes no threads, they just stop showing as tabs.

## Who can use it

- Threads: every member of the chat who can write.
- Topics: only admins can turn them on or off; members create topics and reply in them.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Threads and topics with the All tab. |
| Android | Threads and topics with the All tab. |
| Web | Threads and topics; topics are taken from the threads the web app has loaded. |
| Desktop (Windows, macOS) | Same as web. |

## Limits

- Topics are only a way of displaying threads: older psst versions and other Matrix apps show them as ordinary threads starting with “📌”.
- Renaming edits the topic's first message.
- On the web, a very old topic may only appear after older history has been loaded.

## Privacy: what is encrypted and what the server sees

- **End-to-end encrypted:** the content of messages in threads and the names of topics (the name is the text of the topic's first message).
- **The server sees:** that a message belongs to a thread (the link to the original message), who replied and when, and whether the group has topics turned on.
