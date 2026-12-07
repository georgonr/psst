---
title: LoRa
summary: Optional short messages through your own Meshtastic LoRa radio, even without a mobile network or internet.
screens:
---
With your own Meshtastic LoRa radio connected over Bluetooth, psst can send and receive short messages without a mobile network or internet. The feature is optional: without a radio, all of psst works as usual.

## What it does

- Connects to your **Meshtastic** (LoRa) radio over Bluetooth.
- Sends and receives short text messages over the radio, without internet.
- **Direct messages** between linked psst contacts are end-to-end encrypted by psst with their own keys (X25519, ChaCha20-Poly1305).
- You link a contact's radio to their psst account, so you know who you are writing to over the radio.

## Where to find it

- **iPhone:** the antenna button on the home screen.
- **Android:** the LoRa button in the top bar of the home screen.
- **Linking a contact:** in the details of a direct chat → **Link with LoRa**. psst sends a card with your public key and LoRa node number into the encrypted chat; once the contact does the same, you are linked. A contact can also be linked with a QR code on the LoRa screen.
- LoRa conversations (direct messages to nodes and Meshtastic channels) are on the LoRa screen, not in the psst chat list.

## Turning it on and off

- On the LoRa screen choose **Search for radios over Bluetooth…** and pick your radio. Only then does the app ask for the Bluetooth permission. On the first connection you enter the PIN shown on the radio's display.
- To disconnect: LoRa screen → **Disconnect**, or **Forget this radio**.
- Set the radio's **region** (frequency band) in the Meshtastic app; psst does not change it.

## Who can use it

Anyone with their own Meshtastic radio. Only an encrypted direct chat can be linked with LoRa, and only after the radio is connected.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Yes, only while the app is open. |
| Android | Yes. There is no local notification for a LoRa message while the app is in the background. |
| Web | No. |
| Desktop (Windows, macOS) | No. |

## Limits

- You need your own Meshtastic radio; psst does not sell or configure it.
- **iPhone:** the radio talks to psst only while the app is open (psst does not use Bluetooth in the background).
- **Android:** no notification for a new LoRa message while the app is in the background.
- Radio messages are short (the app shows the byte count) and slow: the radio sends one packet at a time and waits for an acknowledgement.
- LoRa is not available on the web or in the desktop app.

## Privacy: what is encrypted and what the server sees

- LoRa messages do not go through the psst server at all. The server does not even see that you sent them.
- Direct messages between linked contacts are end-to-end encrypted. Other radios in the Meshtastic network see that a radio transmits, but not the content of direct messages.
- Messages to a Meshtastic channel reach every radio on the same channel within range; psst encryption is not used there, only Meshtastic's (with the channel's public default key anyone can read them). A message to a node not linked with psst uses only Meshtastic encryption. The app shows for every message which encryption applies.
- The private key for the radio is created on the phone and never leaves it (Android stores it encrypted with a key from the system key store).
- The linking card is an encrypted message in a direct chat, like any other.

More: [Privacy](/docs/en/privacy).
