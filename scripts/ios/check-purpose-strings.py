#!/usr/bin/env python3
"""PSST (R-2701-FIX, D135): check the privacy purpose strings in a finished psst IPA.

    check-purpose-strings.py <psst-ios-…ipa>

For the app and every extension: prints each *UsageDescription key from Info.plist and checks that every
<lang>.lproj/InfoPlist.strings of that bundle carries the same key (EN and SK texts). The app must have all keys in
REQUIRED_APP (each backed by an API the app uses, see D135). Exit 1 on a missing key, a missing localisation or an
unresolved $(VARIABLE) in a text.
"""
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REQUIRED_APP = {
    "NSCameraUsageDescription",                      # camera picker, QR login, video calls, round video
    "NSMicrophoneUsageDescription",                  # voice messages, calls, walkie-talkie (PushToTalk)
    "NSPhotoLibraryAddUsageDescription",             # save image/video to Photos
    "NSLocationWhenInUseUsageDescription",           # send location / live location
    "NSLocationAlwaysAndWhenInUseUsageDescription",  # binary references requestAlwaysAuthorization (ITMS-90683)
    "NSFaceIDUsageDescription",                      # app lock
    "NSBluetoothAlwaysUsageDescription",             # LoRa (Meshtastic radio over BLE)
}
LANGS = {"en", "sk"}


def plist(path: Path) -> dict:
    out = subprocess.run(["plutil", "-convert", "json", "-o", "-", str(path)], check=True, capture_output=True).stdout
    return json.loads(out)


def main() -> int:
    ipa = Path(sys.argv[1])
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        zipfile.ZipFile(ipa).extractall(tmp)
        app = next(Path(tmp, "Payload").glob("*.app"))
        bundles = [app] + sorted(app.glob("PlugIns/*.appex"))
        for b in bundles:
            info = plist(b / "Info.plist")
            keys = sorted(k for k in info if k.endswith("UsageDescription"))
            print(f"== {b.name}: {info.get('CFBundleShortVersionString')} ({info.get('CFBundleVersion')})")
            if b == app:
                for k in sorted(REQUIRED_APP - set(keys)):
                    print(f"MISSING {k} in Info.plist"); bad += 1
            strings = {p.parent.name.removesuffix(".lproj"): plist(p) for p in b.glob("*.lproj/InfoPlist.strings")}
            if keys:
                for lang in sorted(LANGS - set(strings)):
                    print(f"MISSING {lang}.lproj/InfoPlist.strings"); bad += 1
            for k in keys:
                texts = {"Info.plist": info[k], **{lang: s.get(k) for lang, s in sorted(strings.items())}}
                for where, t in texts.items():
                    if not t:
                        print(f"MISSING {k} in {where}"); bad += 1
                    elif "$(" in t:
                        print(f"UNRESOLVED {k} in {where}: {t}"); bad += 1
                print(f"key {k}: " + " | ".join(f"{w}: {(t or '')[:60]}" for w, t in texts.items()))
    print("RESULT:", "OK" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
