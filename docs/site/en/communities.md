---
title: Communities
summary: A community brings groups and channels under one roof – Announcements channel, one invite link, join on approval and admins.
screens: community
---
A community brings your groups and channels together. It starts with an **Announcements** channel where its admins post, and it can have as many groups and channels as you like. You invite people with a single psst.pro link.

## What it does

- **Announcements:** an encrypted channel with comments, created together with the community; only admins post in it.
- **The community's groups and channels:** new or existing. A new group is either for community members (join with one tap) or private – on approval. An existing invite-only group can be made **Open to community members** when you add it.
- **Invitation:** the link `https://psst.pro/c/…`. Whoever opens it without the app sees the name, description and member count, and download links.
- **Community overview:** Announcements, your groups and channels, and the community's other groups and channels with a **Join** or **Request to join** button.
- **Management:** **Make admin**, remove admin, **Remove from community** (removes the person from all of its groups and channels).
- [Walkie-talkie for a community](/docs/en/walkie-talkie): a new room for the whole community, or turning it on in an existing group or channel.

## Where to find it

{{screens}}

**iPhone:** the **Channels** tab in the bottom bar, section **Communities**. **Android:** in the chat list, the **Communities** filter or tab (with the total unread count). Tap to open a community. Create a new one with the **+** button → **New community**. On web and desktop, communities are in the left panel; inside a community, the left list shows its groups and channels, and **Home** takes you back.

## Turning it on and off

When creating it you choose who can join:

- **Anyone with the link** – anyone who has the link can join; the community is not listed anywhere;
- **Join on approval** – people with the link request to join and an admin approves them.

You leave a community by leaving it; an admin can remove a member.

## Who can use it

- **Community admin** (level 100 in the community): posts in Announcements, adds groups and channels, approves requests, changes admins. A new admin also becomes an admin in the community's groups and channels where you have the permission to do so.
- **Member:** reads Announcements, joins the community's groups and channels.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Create, invite, manage, Communities filter. |
| Android | Create, invite, manage, Communities filter. |
| Web | Create, invite, manage; communities in the left panel. |
| Desktop (Windows, macOS) | Same as web. |

## Limits

- In 27.01 the main **All** list is not grouped under community headings; use the **Communities** filter for that.
- Matrix does not allow lowering the level of another admin with level 100; the app tells you.
- Where a permission is missing, removing someone from the community or adding an admin fails in that room, and the app lists where.
- Older psst versions and other Matrix apps show the community as a space and its rooms as ordinary groups and channels.

## Privacy: what is encrypted and what the server sees

- **End-to-end encrypted:** messages in Announcements, groups and channels, comments and welcome messages.
- **The server sees** (as with any Matrix space): that the community exists, its name, description and icon, which groups and channels belong to it, their join rules, who is a member, who requests to join and who was removed.
- The psst.pro/c/ link page shows a public summary (name, description, member count) only for communities joined by link or on approval.
