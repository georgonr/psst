#!/usr/bin/env python3
"""PSST: fail if https://app.psst.pro/download is behind the latest published build (D59, D119).

  check-download-page.py [--android|--desktop] [--history-head] [manifest.json [test-manifest.json]]
  --android: only the Android files of both channels (used by publish-android-page.sh after an Android release)
  --desktop: only macOS and Windows (used by publish-desktop-page.sh, D120)
  --history-head: older versions only by HEAD (status + Content-Length), without downloading them

Older versions (R-2701-UX): every file listed in https://app.psst.pro/download/history.json must be downloadable
(HEAD 200, Content-Length = size) and its SHA-256 must match history.json — checked by downloading the whole file
(streamed, not stored; about 2 GB for 3 versions × all platforms) unless --history-head. Also: at most 3 older
versions per platform, distinct versions, each older than the current build.

manifest: dist/latest.json (local, default when it exists) or release/latest.json (tracked in git, used in CI);
test manifest: release/latest-test.json (test builds of psst, D119/D120) — or the "test-android" entry of dist/latest.json.
Rule (D119): the APK on the page must never be behind the build that is in Google Play or sent to Google Play
review (every such build is published by sign-release.sh → release/latest.json). For each file: the page must show
the same build with the same SHA-256, or a newer build. D136: the test channel is empty or not older than stable.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = os.environ.get("PSST_DL_BASE", "https://app.psst.pro/download").rstrip("/") + "/"   # local tests
# page key → (manifest platform, file suffix)
STABLE = {"android": ("android", "-arm64.apk"), "android-armv7": ("android", "-armv7.apk"),
          "android-x86_64": ("android", "-x86_64.apk"), "android-aab": ("android", ".aab"),
          "windows": ("windows", ("-setup.exe", ".msi")), "macos": ("macos", ".dmg")}   # R-2701-UX: setup.exe
TEST = {"test-android": ("android", "-arm64.apk"), "test-android-armv7": ("android", "-armv7.apk"),
        "test-android-x86_64": ("android", "-x86_64.apk")}


def fetch(name):
    return json.loads(subprocess.run(["curl", "-fsSL", "--max-time", "30", BASE + name], check=True,
                                     capture_output=True).stdout)


def compare(local, page, mapping, label):
    bad = 0
    for key, (plat, suffix) in mapping.items():
        e = local.get(plat)
        p = page.get(key)
        suffixes = suffix if isinstance(suffix, tuple) else (suffix,)
        files = [x for x in e["files"] if x["name"].endswith(suffixes)] if e else []
        # the page's own file of this build if the manifest has it (Windows b42: .msi and -setup.exe), else by suffix
        f = next((x for x in files if p and x["name"] == p.get("file")), None) \
            or next((x for s in suffixes for x in files if x["name"].endswith(s)), None)
        if not f:
            continue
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


def head(url):
    out = subprocess.run(["curl", "-sSI", "--max-time", "60", url], capture_output=True, text=True).stdout
    status = out.split("\n", 1)[0].split(" ")[1] if out.startswith("HTTP") else "?"
    length = next((ln.split(":", 1)[1].strip() for ln in out.splitlines() if ln.lower().startswith("content-length:")), "")
    return status, int(length) if length.isdigit() else -1


def sha256_url(url):
    h = hashlib.sha256()
    p = subprocess.Popen(["curl", "-fsSL", "--max-time", "1800", url], stdout=subprocess.PIPE)
    for chunk in iter(lambda: p.stdout.read(1 << 20), b""):
        h.update(chunk)
    return h.hexdigest() if p.wait() == 0 else None


def check_history(keys, full=True):
    """R-2701-UX: history.json (older versions) — every file downloadable with the listed size and SHA-256."""
    try:
        hist = fetch("history.json")
    except subprocess.CalledProcessError:
        print("MISSING [history] the page has no history.json")
        return 1
    page = fetch("latest.json")
    bad = 0
    for key in sorted(hist):
        if key not in keys:
            continue
        lst, cur = hist[key], page.get(key, {})
        older = [e for e in lst if e.get("version") != cur.get("version")]
        if len(older) > 3 or len({e.get("version") for e in lst}) != len(lst):
            print(f"BAD     [history] {key}: {len(older)} older entries / duplicate versions")
            bad += 1
        for e in lst:
            url = BASE + e["path"]
            if cur and e["build"] >= cur.get("build", 0):
                print(f"BAD     [history] {key} b{e['build']} is not older than the current b{cur['build']}")
                bad += 1
            status, length = head(url)
            if status != "200" or length != e["size"]:
                print(f"BROKEN  [history] {key} {e['file']}: HTTP {status}, {length} bytes, history.json says {e['size']}")
                bad += 1
                continue
            if full:
                got = sha256_url(url)
                if got != e["sha256"]:
                    print(f"MISMATCH [history] {key} {e['file']}: SHA-256 {got}, history.json {e['sha256']}")
                    bad += 1
                    continue
            print(f"OK      [history] {key} {e.get('version') or '?'} b{e['build']} ({e['file']}, {e['size']} bytes"
                  + (", SHA-256 verified)" if full else ", HEAD only)"))
    return bad


def main():
    only_android = "--android" in sys.argv
    only_desktop = "--desktop" in sys.argv
    history_full = "--history-head" not in sys.argv
    if not history_full:
        sys.argv.remove("--history-head")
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
    bad += check_history(set(STABLE), history_full)
    print(f"compared {src} (+ test channel, older versions) with {BASE}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
