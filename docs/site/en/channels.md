---
title: Channels and comments
summary: Channels where admins post and everyone else reads and comments – creating, subscribers, comments, forwarding with source.
screens: channel
---
In a channel, you and the admins you choose post. Everyone else (subscribers) reads, reacts and comments. A channel created in psst is end-to-end encrypted like every chat.

## What it does

- **Posts** are written only by the channel's admins (level 50 and above).
- **Comments:** under every post there is **Comment** or the comment count (1 comment, 2 comments, …). Comments live in a thread and the count updates live.
- **Subscriber count**, **Mute** (no notifications from the channel) and **Channel link** in the channel details.
- **Forwarding a post with its source:** the recipient sees “Forwarded from …” and a footer under the text with a link to the original post.
- A [welcome message](/docs/en/welcome) for new subscribers and a [walkie-talkie](/docs/en/walkie-talkie), if an admin turns it on.

## Where to find it

{{screens}}

**iPhone:** the **Channels** tab in the bottom bar (communities and channels outside them; a community's channels are inside it). New channel: the **+** button in the chat list → **New channel**, or inside a community → **New channel**. Enter a name, an optional description and an optional **Channel address**, and choose **Who can join**:

- **Anyone with the link** – the channel is not listed anywhere; people join through its psst.pro link;
- **Only invited people** – people join only when you invite them;
- **Members of the community** – in a community: only its members can join, with one tap.

## Turning it on and off

A channel is a separate kind of chat; it cannot be turned off, only left or (by an admin) emptied of members. Each subscriber mutes it for themselves. The welcome message, walkie-talkie and forwarding ban are turned on by an admin in the channel settings and are off by default.

## Who can use it

- **Channel admin:** writes posts, changes settings, sees and shares the link.
- **Subscriber:** reads, reacts, comments, mutes the channel, forwards (unless the forwarding ban is on).

## Platforms

| Platform | Status |
|---|---|
| iPhone | Create, posts, comments, subscribers, mute, link, forwarding with source. |
| Android | Same as iPhone. |
| Web | Same; when a channel is opened, the web app also joins its comment discussion. |
| Desktop (Windows, macOS) | Same as web. |

## Limits

- psst creates two encrypted rooms for a channel: the channel and its discussion group for comments (“<name> – discussion”). Older psst versions and other Matrix apps show them as two ordinary chats.
- New subscribers do not receive the keys for posts from before they joined, so they may not see older encrypted posts.
- The forwarding ban only works in psst apps.

## Privacy: what is encrypted and what the server sees

- **End-to-end encrypted:** posts, comments, the welcome message and the source of a forwarded post (it is inside the encrypted content).
- **The server sees:** the channel's name, description, address and icon, the list of subscribers and admins, who posts and when, the join rules and the link between the channel, its discussion and its community.
- **Public channels published in the server's room directory are not end-to-end encrypted** – the server sees their content, new members see the whole history and they can be searched on the server. A channel created with **New channel** is encrypted; the room details show whether a room is encrypted.
