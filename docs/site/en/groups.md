---
title: Groups
summary: Group chats – creating, inviting, admins, settings and what the server sees.
screens: list, chat
---
A group is a chat between several people. A group created in psst is private and end-to-end encrypted, just like a direct chat.

## What it does

- Everything you know from [chats](/docs/en/chats): messages, files, voice messages, round videos, checklists, disappearing and scheduled messages.
- Group voice and video calls, see [Calls](/docs/en/calls).
- [Topics](/docs/en/threads): the group's threads shown as tabs above the messages.
- A [welcome message](/docs/en/welcome) for new members.
- [Screen protection and forwarding ban](/docs/en/screen-protection).
- [Walkie-talkie](/docs/en/walkie-talkie): an admin can turn it on in the group.
- A group can belong to a [community](/docs/en/communities).

## Where to find it

{{screens}}

Create a new group with the **+** button in the chat list (New room). Invite members by their exact account name or with the `https://psst.pro/r/…` link found in the group details. The group settings (name, description, icon, permissions, who can see history, disappearing messages, topics, walkie-talkie) are in the group details – tap its name in the header.

## Turning it on and off

Encryption is turned on automatically in a group created in psst and cannot be turned off. Topics, welcome message, walkie-talkie, disappearing messages, screen protection and the forwarding ban are turned on and off by an admin in the group settings; all are off by default. To leave a group, open its details → **Leave room**.

## Who can use it

- **Member:** writes, calls, joins the walkie-talkie when it is on.
- **Moderator** (level 50): can also remove members and change settings that require level 50 – for example turning on the walkie-talkie.
- **Admin** (level 100): everything, including other people's permissions. The group's creator is an admin.

Who may invite is set in the group's permissions.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Create, invite, manage members and settings. |
| Android | Create, invite, manage members and settings. |
| Web | Create, invite, manage members and settings. |
| Desktop (Windows, macOS) | Same as web. |

## Limits

- You invite people only by their exact account name or by link; there is no member directory.
- New members of an encrypted group cannot read messages from before they joined if the history setting does not allow it or if their devices do not have the keys.
- Another admin with the same level (100) cannot be demoted – that is how Matrix works.
- Older apps and other Matrix apps show the group as an ordinary room; psst features (topics as tabs, walkie-talkie, welcome card) are missing there.

## Privacy: what is encrypted and what the server sees

- **End-to-end encrypted:** the content of messages, files, voice messages and calls.
- **The server sees:** the group's name, description and icon, the member list and their permissions, who writes and when (not what), and the group settings (for example whether walkie-talkie or disappearing messages are on).
- **Public rooms** published in the server's room directory are not end-to-end encrypted. The server sees their content and new members see the whole history. The room details show whether a room is encrypted.
