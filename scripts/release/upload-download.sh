#!/usr/bin/env bash
# PSST: publish one build on https://app.psst.pro/download (D59) and verify it over HTTPS.
#
#   scripts/release/upload-download.sh <platform> <file> ["what changed"]
#   platform: android, android-armv7, android-x86_64, android-aab, windows, macos (stable channel, latest.json)
#             test-android, test-android-armv7, test-android-x86_64 (test channel "psst lab", latest-test.json, D119)
#
# - file must follow the naming convention (BUILD.md): psst-<platform>-<YYYYMMDD>-b<N>[-arm64].<apk|msi|dmg>
# - upload over SSH as psst-dl (key restricted to server/scripts/downloads.py; it checks SHA-256, refuses older
#   builds, updates the page and deletes the previous file of the platform)
# - then downloads the file from the public URL and compares SHA-256; any mismatch → exit 1 (build fails)
#
# Key: $PSST_DL_KEY (CI: from secret) or ~/psst-keys/psst-dl-upload. Host: $PSST_DL_HOST (default 204.168.160.131).
set -euo pipefail
PLATFORM="${1:?platform}"; FILE="${2:?file}"; NOTE="${3:-}"
HOST="${PSST_DL_HOST:-204.168.160.131}"
KEY="${PSST_DL_KEY:-$HOME/psst-keys/psst-dl-upload}"
BASE="${PSST_DL_BASE:-https://app.psst.pro/download}"
KNOWN="${PSST_DL_KNOWN_HOSTS:-}"
die() { echo "ERROR: $*" >&2; exit 1; }
[ -f "$FILE" ] || die "missing $FILE"
[ -f "$KEY" ] || die "missing upload key $KEY"
NAME="$(basename "$FILE")"
# android-armv7 / -x86_64 / -aab (D87, D119) are files of the Android build: psst-android-…-armv7.apk, psst-android-….aab
# test-* (D119): psst lab, files psst-lab-android-…; the page keeps it in latest-test.json
CHANNEL_JSON=latest.json; PREFIX=psst
if [[ "$PLATFORM" == test-* ]]; then CHANNEL_JSON=latest-test.json; PREFIX=psst-lab; fi
FAMILY="${PLATFORM#test-}"; FAMILY="${FAMILY%%-*}"
[[ "$NAME" =~ ^$PREFIX-$FAMILY-([0-9]{8})-b([0-9]+)(-arm64|-armv7|-x86_64)?\.(apk|aab|msi|dmg)$ ]] || die "$NAME does not follow the naming convention for $PLATFORM"
DATE="${BASH_REMATCH[1]}"; BUILD="${BASH_REMATCH[2]}"
# D119: the app id decides the channel — psst (eu.macet.psst) never goes to the test channel and psst lab
# (eu.macet.psst.lab) never to the stable one, so a test build can never overwrite psst on a phone
if [[ "$NAME" == *.apk ]]; then
  AAPT2="${PSST_AAPT2:-$(ls -d "${PSST_TOOLS_DIR:-$HOME/.psst-tools}"/build-tools-*/aapt2 2>/dev/null | sort -V | tail -1)}"
  [ -x "$AAPT2" ] || die "aapt2 not found (PSST_AAPT2 or ~/.psst-tools/build-tools-*/aapt2) — cannot check the app id"
  PKG="$("$AAPT2" dump packagename "$FILE" 2>/dev/null)" || die "cannot read the app id of $NAME"
  WANT=eu.macet.psst; [[ "$PLATFORM" == test-* ]] && WANT=eu.macet.psst.lab
  [ "$PKG" = "$WANT" ] || die "$NAME has app id '$PKG', the $PLATFORM channel needs '$WANT'"
fi
sha() { if command -v sha256sum >/dev/null; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
SHA="$(sha "$FILE")"
SSH_OPTS=(-i "$KEY" -o IdentitiesOnly=yes -o BatchMode=yes -o ServerAliveInterval=30)
if [ -n "$KNOWN" ]; then SSH_OPTS+=(-o UserKnownHostsFile="$KNOWN" -o StrictHostKeyChecking=yes)
else SSH_OPTS+=(-o StrictHostKeyChecking=accept-new); fi
NOTE_B64="$(printf '%s' "$NOTE" | base64 | tr -d '\n')"

echo "==> uploading $NAME ($(du -h "$FILE" | cut -f1), sha256 $SHA) to $BASE"
for i in 1 2 3; do
  if ssh "${SSH_OPTS[@]}" "psst-dl@$HOST" put "$PLATFORM" "$NAME" "$SHA" "$BUILD" "$DATE" "${NOTE_B64:-}" < "$FILE"; then break; fi
  [ "$i" = 3 ] && die "upload failed"
  echo "upload attempt $i failed, retrying"; sleep 10
done

echo "==> verifying over HTTPS"
TMP="$(mktemp)"; trap 'rm -f "$TMP"' EXIT
curl -fsSL --retry 3 -o "$TMP" "$BASE/files/$NAME" || die "download of $BASE/files/$NAME failed"
GOT="$(sha "$TMP")"
[ "$GOT" = "$SHA" ] || die "SHA-256 mismatch after upload: page serves $GOT, build is $SHA"
PAGE_BUILD="$(curl -fsSL "$BASE/$CHANNEL_JSON" | python3 -c "import json,sys; e=json.load(sys.stdin).get('$PLATFORM',{}); print(e.get('build'), e.get('sha256'))")"
[ "$PAGE_BUILD" = "$BUILD $SHA" ] || die "$CHANNEL_JSON shows '$PAGE_BUILD', expected '$BUILD $SHA'"
curl -fsSL "$BASE/" | grep -q "$NAME" || die "download page does not list $NAME"
echo "OK: $BASE/ serves $PLATFORM b$BUILD ($NAME), SHA-256 verified"
