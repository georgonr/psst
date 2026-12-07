#!/usr/bin/env python3
"""PSST: fail if https://app.psst.pro/download is behind the latest published build (D59, D119).

  check-download-page.py [--android] [manifest.json [test-manifest.json]]
  --android: only the Android files of both channels (used by publish-android-page.sh after an Android release)
  --desktop: only macOS and Windows (used by publish-desktop-page.sh, D120)

manifest: dist/latest.json (local, default when it exists) or release/latest.json (tracked in git, used in CI);
test manifest: release/latest-test.json (test builds of psst, D119/D120) — or the "test-android" entry of dist/latest.json.
Rule (D119): the APK on the page must never be behind the build that is in Google Play or sent to Google Play
review (every such build is published by sign-release.sh → release/latest.json). For each file: the page must show
the same build with the same SHA-256, or a newer build. D136: the test channel is empty or not older than stable.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://app.psst.pro/download/"
# page key → (manifest platform, file suffix)
STABLE = {"android": ("android", "-arm64.apk"), "android-armv7": ("android", "-armv7.apk"),
          "android-x86_64": ("android", "-x86_64.apk"), "android-aab": ("android", ".aab"),
          "windows": ("windows", ".msi"), "macos": ("macos", ".dmg")}
TEST = {"test-android": ("android", "-arm64.apk"), "test-android-armv7": ("android", "-armv7.apk"),
        "test-android-x86_64": ("android", "-x86_64.apk")}


def fetch(name):
    return json.loads(subprocess.run(["curl", "-fsSL", "--max-time", "30", BASE + name], check=True,
                                     capture_output=True).stdout)


def compare(local, page, mapping, label):
    bad = 0
    for key, (plat, suffix) in mapping.items():
        e = local.get(plat)
        f = next((x for x in e["files"] if x["name"].endswith(suffix)), None) if e else None
        if not f:
            continue
        p = page.get(key)
        if not p or p["build"] < e["build"]:
            print(f"BEHIND  [{label}] {key}: page {('b' + str(p['build'])) if p else 'nothing'}, latest b{e['build']} ({f['name']})")
            bad += 1
        elif p["build"] == e["build"] and p["sha256"] != f["sha256"]:
            print(f"MISMATCH [{label}] {key} b{e['build']}: page {p['sha256'][:16]}… local {f['sha256'][:16]}…")
            bad += 1
        else:
            print(f"OK      [{label}] {key}: page b{p['build']} ({p['file']})"
                  + ("" if p["build"] == e["build"] else f" — newer than b{e['build']}"))
    return bad


def main():
    only_android = "--android" in sys.argv
    only_desktop = "--desktop" in sys.argv
    if only_android:
        sys.argv.remove("--android")
        for k in ("windows", "macos"):
            STABLE.pop(k)
    if only_desktop:
        sys.argv.remove("--desktop")
        for k in [k for k in STABLE if k.startswith("android")]:
            STABLE.pop(k)
        TEST.clear()
    dist = ROOT / "dist/latest.json"
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else (dist if dist.exists() else ROOT / "release/latest.json")
    local = json.loads(src.read_text())
    if len(sys.argv) > 2:
        test = json.loads(Path(sys.argv[2]).read_text())
    elif "test-android" in local:
        test = {"android": local["test-android"]}
    else:
        p = ROOT / "release/latest-test.json"
        test = json.loads(p.read_text()) if p.exists() else {}
    bad = compare(local, fetch("latest.json"), STABLE, "stable")
    try:
        page_test = fetch("latest-test.json")
    except subprocess.CalledProcessError:
        page_test = None
        if test:
            print("BEHIND  [test] the page has no latest-test.json"); bad += 1
    if page_test is not None:
        bad += compare(test, page_test, TEST, "test")
        # DL-2701 (D136): the test channel must never offer an older build than the stable channel
        page_stable = fetch("latest.json")
        if "android" in page_stable and "test-android" in page_test \
                and page_test["test-android"]["build"] < page_stable["android"]["build"]:
            print(f"STALE   [test] test-android b{page_test['test-android']['build']} is older than stable "
                  f"b{page_stable['android']['build']} — clear it: scripts/release/clear-test-channel.sh")
            bad += 1
    print(f"compared {src} (+ test channel) with {BASE}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
