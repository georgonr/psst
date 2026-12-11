---
title: LoRa (psstCore)
summary: Short messages through your own psstCore device (MeshCore protocol), even without a mobile network or internet, right in your psst conversations.
screens:
---
With a **psstCore** device connected over Bluetooth, psst sends short messages over LoRa radio even when you have no mobile network or internet. psstCore is a device with psst firmware built on the open **MeshCore** protocol. The feature is optional: without a device, all of psst works as usual.

## What it does

- Connects to your psstCore device over Bluetooth. You enter the device PIN once; after that psst connects by itself.
- On the first connection it sets the Slovak preset (869.618 MHz, BW 62.5 kHz, SF 7, CR 5) if the device does not have it yet. Nothing else needs to be set up.
- **Contacts are linked automatically:** when you have an encrypted direct conversation with someone in psst and you both have a psstCore device, psst exchanges your MeshCore public keys through that conversation. Then you can write to each other over LoRa without manual pairing.
- LoRa messages appear **in the same conversation** as ordinary messages. Messages are marked **📡 LoRa** or **🌐 Internet** (in conversations linked to LoRa).
- When you are offline, psst offers to send over LoRa. The **LoRa only** switch in a conversation sends messages only over LoRa, never over the internet.
- **LoRa channels:** you create a private channel from a conversation or group — psst generates a random 16-byte secret key and sends it to the members through the encrypted conversation. You can also join the public channel and #hashtag channels.

## Where to find it

- **iPhone:** the **LoRa** tab in the bottom bar.
- **Android:** the **LoRa** button in the top bar of the home screen.
- The LoRa screen shows the device state (connection, battery, signal), contacts in range, channels and messages from devices that are not your psst contacts.
- **Private channel and LoRa only:** in the conversation details, LoRa section.

## Turning it on and off

- On the LoRa screen choose **Find psstCore device** and select it. Only then does the app ask for the Bluetooth permission. The system asks for the device PIN once – enter it within 30 seconds, otherwise the device cancels pairing and you search and select it again.
- To disconnect: **Disconnect**; to remove it completely: **Forget device**.
- If you used a Meshtastic radio before: psst no longer supports it and tells you once when you first start the new version.

## Who can use it

Anyone with a psstCore device (or another MeshCore device with Bluetooth companion firmware). Automatic linking works between people who share an encrypted direct conversation in psst.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Yes, while the app is open. |
| Android | Yes. Notifies about LoRa messages in the background as long as the system keeps the app running. |
| Web | No. |
| Desktop (Windows, macOS) | No. |

## Limits

- LoRa messages are short (the app shows the byte count) and slow; attachments, voice messages and calls do not go over LoRa.
- Range depends on the terrain and on other MeshCore nodes (repeaters) nearby.
- LoRa messages are stored only on the phone that sent or received them — not on the psst server and not on your other devices.
- **iPhone:** the device communicates only while the app is open (psst does not use Bluetooth in the background).

## Privacy: what is encrypted and what the server sees

- LoRa messages do not go through the psst server at all. The server only sees the encrypted message with the key (a MeshCore public key for a contact, the secret key for a private channel) that psst sends to your encrypted conversation — it cannot read its content.
- **Direct messages** are encrypted by the device as defined by the MeshCore protocol: the sender's private key and the recipient's public key (Ed25519, X25519 key exchange) give a shared key; the message is encrypted with AES-128 and checked with a truncated HMAC-SHA256 (2 bytes). The key for a pair never changes (no forward secrecy) and the AES mode is ECB — this is weaker than the encryption of ordinary psst messages.
- A **private channel** is encrypted with AES-128 using the channel's 16-byte secret key; anyone who has the key can read it.
- **The public channel and #hashtag channels are not private:** the public channel key is publicly known and a #hashtag channel key can be derived from its name.
- **What other nodes in the network see (without keys):** that you transmit; the packet type (message, acknowledgement, node advert); for a direct message 1-byte fingerprints of the sender's and recipient's keys; for a channel a 1-byte channel fingerprint; the route through repeaters (short node fingerprints); the message size and delivery acknowledgements.
- A **node advert** is unencrypted and signed: it contains the public key, the device name and its location if one is set on the device. psst does not set a location on the device.
- In a channel message the sender's device name is part of the encrypted text — only people with the channel key see it.

More: [Privacy](/docs/en/privacy).
