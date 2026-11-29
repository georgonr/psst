#!/usr/bin/env bash
# PSST (D119): mandatory step of every Android release — put the build on https://app.psst.pro/download in the right
# channel and verify it. Called by scripts/android/sign-release.sh (stable / test); can be rerun by hand.
#
#   scripts/release/publish-android-page.sh <stable|test> <dir> <build> <YYYYMMDD> ["what changed"]
#
# stable: psst-android-<date>-b<N>-{arm64,armv7,x86_64}.apk + psst-android-<date>-b<N>.aab → latest.json
# test:   psst-test-android-<date>-b<N>-{arm64,armv7,x86_64}.apk (test build of psst, D120) → latest-test.json
# Each file: upload over SSH (psst-dl), download over HTTPS, compare SHA-256 (upload-download.sh, it also checks the
# app id eu.macet.psst and the "-test" marker per channel). Then check-download-page.py compares both channels with dist/latest.json.
# Any failure: <dir>/RELEASE-INCOMPLETE-b<N>.txt + exit 1 — the release is not finished (no Google Play upload).
set -uo pipefail
CHANNEL="${1:?stable|test}"; DIR="${2:?dir}"; BUILD="${3:?build}"; DATE="${4:?YYYYMMDD}"; NOTE="${5:-}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
MARK="$DIR/RELEASE-INCOMPLETE-b$BUILD.txt"
case "$CHANNEL" in
  stable) PREFIX=psst-android; KEYS=(android:-arm64.apk android-armv7:-armv7.apk android-x86_64:-x86_64.apk android-aab:.aab) ;;
  test)   PREFIX=psst-test-android; KEYS=(test-android:-arm64.apk test-android-armv7:-armv7.apk test-android-x86_64:-x86_64.apk) ;;
  *) echo "channel must be stable or test" >&2; exit 2 ;;
esac
fail() {
  { echo "psst Android b$BUILD ($CHANNEL) — VYDANIE NEDOKONČENÉ / RELEASE INCOMPLETE ($(date -u +%FT%TZ))"
    echo "Dôvod / reason: $*"
    echo "Stránka https://app.psst.pro/download nemá tento build. Do Google Play ho neposielajte, kým tento krok neprejde:"
    echo "  scripts/release/publish-android-page.sh $CHANNEL $DIR $BUILD $DATE"; } > "$MARK"
  echo >&2; echo "!!! RELEASE INCOMPLETE: $* — see $MARK" >&2
  exit 1
}
[ -f "$DIR/$PREFIX-$DATE-b$BUILD-arm64.apk" ] || fail "missing $PREFIX-$DATE-b$BUILD-arm64.apk in $DIR"
for kv in "${KEYS[@]}"; do
  key="${kv%%:*}"; suffix="${kv#*:}"; f="$DIR/$PREFIX-$DATE-b$BUILD$suffix"
  if [ ! -f "$f" ]; then
    [ "$key" = "${KEYS[0]%%:*}" ] && fail "missing $f"
    echo "(no $(basename "$f") in this build — skipped)"; continue
  fi
  "$ROOT/scripts/release/upload-download.sh" "$key" "$f" "$NOTE" || fail "upload/verification of $(basename "$f") failed"
done
python3 "$ROOT/scripts/release/check-download-page.py" --android || fail "check-download-page.py: the page is behind dist/latest.json"
rm -f "$MARK"
echo "RELEASE COMPLETE: Android b$BUILD ($CHANNEL) is on https://app.psst.pro/download, SHA-256 verified"
