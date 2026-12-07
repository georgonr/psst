---
title: Welcome message
summary: An admin sets a greeting that new members of a group, channel or community see as a card after joining.
screens: channel
---
A welcome message is a short text for new members – for example the group's rules or links to get started. After joining, a new member sees it as a **Welcome** card above the messages.

## What it does

- A new member sees a card with the greeting. The card is not an unread message and does not trigger a notification. They close it with **Close**, and the app remembers that on this device.
- Other members do not see the card. Only people who joined after the message was set get the card; those who were already in the room do not.
- In a community the welcome message is stored in its Announcements channel and is seen by new community members.

## Where to find it

{{screens}}

- **Group or channel:** details (tap the name in the header) → settings → **Welcome message**.
- **Community:** community overview → **Welcome message**.

Write the text in the editor (at most 1,000 characters) and choose **Save**.

## Turning it on and off

It is off by default. Saving a text turns it on (“On — new members see it when they join.”); **Turn off** turns it off.

## Who can use it

- **Set and turn off:** admins of the group, channel or community (level 50 and above).
- **See it:** new members. There is no welcome message in direct chats.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Setting it and showing the card. As an admin's device it re-sends the message to a new member only while the room is open. |
| Android | Setting it and showing the card. |
| Web | Setting it and showing the card. |
| Desktop (Windows, macOS) | Same as web. |

## Limits

- A new member does not receive the encryption keys from before they joined, so the admins' devices send the message again after they join (after a random wait of 5–60 s). **The card appears only once a device of one of the admins running psst 27.01 or later has been online after the join.** On iPhone the admin must have the room open.
- Older psst versions and other Matrix apps do not show the card.
- No bot or server process sends the message – the admins' devices do.

## Privacy: what is encrypted and what the server sees

- **End-to-end encrypted:** the text of the welcome message, like any message.
- **The server sees:** that the room has a welcome message turned on and the ID of that event (a flag in the room state), and when and by whom it was sent (also again after a new member joins), but not its content.
