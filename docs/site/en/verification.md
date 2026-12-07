---
title: Device verification and key backup
summary: Why and how to confirm a new device, how the recovery key works and how the encryption key backup works.
screens: settings
---
Encrypted messages can only be read on devices that have the keys. That is why you have to confirm a new device – with another of your signed-in devices or with your recovery key. Until you do, psst does not let the new sign-in continue.

## What it does

- **Device verification:** the new device and one of your already signed-in devices show the same set of emoji. If they match, you confirm on both and the new device gets access to the keys. Instead of emoji you can scan a QR code (see the platform table).
- **Recovery key:** a long key that confirms a new device even without another device and unlocks the key backup.
- **Key backup:** the keys of your encrypted chats are stored on the server, encrypted with the recovery key. That is why you also see older history on a new device.
- **Verifying another person:** in their profile you can check that you are talking to the right person (also by comparing emoji).

## Where to find it

{{screens}}

- At the first sign-in on a new device: **Use another device** or **Use recovery key**.
- Recovery key and backup: Settings → **Encryption**.

## Turning it on and off

Verifying a new device is mandatory and cannot be turned off. You create the recovery key in the encryption settings; this also turns on the key backup. You can change the key there too.

> Do not choose **Reset identity** just because you do not have your recovery key at hand. After a reset, older encrypted messages can no longer be read on the new device.

## Who can use it

Every user, for their own devices.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Verification by comparing emoji, recovery key, key backup. |
| Android | Verification by emoji or by scanning a QR code, recovery key, key backup. |
| Web | Verification by emoji; can show a QR code for an Android phone to scan. Recovery key, key backup. |
| Desktop (Windows, macOS) | Same as web. |

## Limits

- Without another signed-in device and without the recovery key, older encrypted messages cannot be read – not even with the operator's help.
- psst never keeps the recovery key in readable form. If you lose it, you can only create a new one from a signed-in, verified device.
- If your new device cannot be verified, psst shows it as unverified; others in encrypted chats can see that.

## Privacy: what is encrypted and what the server sees

- The server sees the list of your devices and their public keys (needed so others can encrypt for you).
- The key backup on the server is encrypted with your recovery key, which only you have. The server cannot read it.
- A verification request may wake your other devices with a notification; the notification contains nothing from your messages.
