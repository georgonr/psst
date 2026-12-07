---
title: Account and sign-in
summary: Creating an account, signing in through the psst server, signing in a new device with a QR code, changing the password, app lock and deleting the account.
screens: settings, profile
---
A psst account looks like `@name:psst.pro`. It is created and managed on our server's sign-in page (chat.psst.pro/auth), which the apps open in the system browser or in an in-app browser window.

## What it does

- **Creating an account:** anyone aged 18 or over picks an account name and a password, passes the hCaptcha check and confirms their age and the [Terms](/terms). No e-mail is required.
- **Signing in:** account name and password on the psst server page. The first sign-in on a new device has to be confirmed (see [Device verification and key backup](/docs/en/verification)).
- **Sign-in with a QR code:** on a signed-in web or desktop app choose **Link new device** and a QR code appears; on the new phone choose **Sign in with QR code** and scan it. Then you copy a two-digit code and approve the access on the server page. You have 5 minutes for the whole procedure.
- **Account management:** change the password, see the signed-in devices and sign them out, delete the account.
- **App lock** (iPhone and Android): a PIN, optionally with Face ID or a fingerprint.

## Where to find it

{{screens}}

- **iPhone and Android:** Settings → **Manage account & devices** opens the account page on the server. The app lock is in the settings under **Screen lock**.
- **Web and desktop:** Settings → **Account** → **Manage account**. To sign in another device: **Link new device**.
- The account page is also available directly at [chat.psst.pro/auth/account](https://chat.psst.pro/auth/account/).

## Turning it on and off

The account exists until you delete it. The app lock is off by default; turn it on in the settings. To sign a device out, remove it in the settings (**Remove this device**) or sign it out on the account page.

**Deleting the account:** Settings → **Manage account & devices** → **Delete account** → confirm. The full procedure, including an e-mail request without signing in, is at [psst.pro/delete-account](/delete-account). A deleted account cannot be restored and its name cannot be used again.

## Who can use it

Anyone aged 18 or over. If you forget your password, the server admin can set a new one on request via [Help and contact](/support); older encrypted messages, however, nobody can restore without the recovery key.

## Platforms

| Platform | Status |
|---|---|
| iPhone | Sign-up, sign-in and QR sign-in; app lock with Face ID. |
| Android | Sign-up, sign-in and QR sign-in; app lock with fingerprint. |
| Web | Sign-up, sign-in; shows the QR code to sign in another device. No app lock. |
| Desktop (Windows, macOS) | Same as web; sign-in happens in the system browser. No app lock. |

## Limits

- People cannot be searched by part of a name and the member list cannot be browsed; you find them only by their exact account name.
- Only a few accounts can be created from one IP address in a short time (abuse protection).
- QR sign-in must be completed within 5 minutes.
- Bulk or automated account creation is forbidden by the Terms.

## Privacy: what is encrypted and what the server sees

- The server stores your account name, display name, avatar, password (only as a hash), the list of your devices and IP addresses at sign-in. An e-mail address only if you add one.
- The hCaptcha check at sign-up processes your IP address and browser data (details in the [Privacy Policy](/privacy)).
- When the account is deleted, the profile is erased. Messages others have already received stay with them; in encrypted chats the server holds them only encrypted.
