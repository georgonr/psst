#!/usr/bin/env bash
# PSST (D120): mandatory step of every finished desktop build — the download page must never offer an older finished
# and verified build than the newest one (D119 extended to macOS and Windows). Called by
# scripts/desktop/build-mac-local.sh; CI web-desktop.yml (job publish-downloads) does the same for its builds.
#
#   scripts/release/publish-desktop-page.sh <macos|windows> <file> ["what changed"]
#
# macos: BEFORE anything is uploaded the DMG and the app inside must pass codesign --verify (--deep --strict for the
#        app), Gatekeeper (spctl: DMG primary signature, app exec → "Notarized Developer ID") and xcrun stapler validate
#        (DMG and app), and webapp.asar must not be empty (b39). Then upload + HTTPS SHA-256 check
#        (upload-download.sh), the page marks the build as signed (D69), check-download-page.py --desktop.
# windows: upload + HTTPS SHA-256 check + check-download-page.py --desktop.
# Any failure: <dir>/RELEASE-INCOMPLETE-<platform>-b<N>.txt + exit 1; a build that fails verification is NOT uploaded.
set -uo pipefail
PLATFORM="${1:?macos|windows}"; FILE="${2:?file}"; NOTE="${3:-}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
NAME="$(basename "$FILE")"
[[ "$NAME" =~ ^psst-$PLATFORM-([0-9]{8})-b([0-9]+)(-setup\.exe|\.dmg|\.msi)$ ]] || { echo "$NAME does not follow psst-$PLATFORM-<date>-b<N>" >&2; exit 2; }
BUILD="${BASH_REMATCH[2]}"
MARK="$(dirname "$FILE")/RELEASE-INCOMPLETE-$PLATFORM-b$BUILD.txt"
fail() {
  { echo "psst $PLATFORM b$BUILD — VYDANIE NEDOKONČENÉ / RELEASE INCOMPLETE ($(date -u +%FT%TZ))"
    echo "Dôvod / reason: $*"
    echo "Stránka https://app.psst.pro/download tento build neponúka. Po oprave zopakujte:"
    echo "  scripts/release/publish-desktop-page.sh $PLATFORM $FILE"; } > "$MARK"
  echo >&2; echo "!!! RELEASE INCOMPLETE: $* — see $MARK" >&2
  exit 1
}
[ -f "$FILE" ] || fail "missing $FILE"

if [ "$PLATFORM" = macos ]; then
  echo "==> verifying $NAME (signature, notarization, staple) before publishing"
  codesign --verify --strict --verbose=2 "$FILE" >/dev/null 2>&1 || fail "codesign --verify of the DMG failed"
  spctl -a -t open --context context:primary-signature -vv "$FILE" 2>&1 | grep -q "source=Notarized Developer ID" \
    || fail "Gatekeeper (spctl) does not accept the DMG as Notarized Developer ID"
  xcrun stapler validate "$FILE" >/dev/null 2>&1 || fail "the DMG has no valid stapled notarization ticket"
  MNT="$(mktemp -d)"
  hdiutil attach -nobrowse -readonly -mountpoint "$MNT" "$FILE" >/dev/null || fail "cannot mount the DMG"
  APP="$(ls -d "$MNT"/*.app 2>/dev/null | head -1)"
  ok=1; why=""
  [ -n "$APP" ] || { ok=0; why="no .app in the DMG"; }
  [ "$ok" = 0 ] || codesign --verify --deep --strict "$APP" >/dev/null 2>&1 || { ok=0; why="codesign --verify --deep --strict of the app failed"; }
  [ "$ok" = 0 ] || spctl -a -t exec -vv "$APP" 2>&1 | grep -q "source=Notarized Developer ID" || { ok=0; why="Gatekeeper does not accept the app"; }
  [ "$ok" = 0 ] || xcrun stapler validate "$APP" >/dev/null 2>&1 || { ok=0; why="the app has no stapled ticket"; }
  ASAR="$APP/Contents/Resources/webapp.asar"
  [ "$ok" = 0 ] || [ "$(stat -f %z "$ASAR" 2>/dev/null || echo 0)" -gt 10000000 ] || { ok=0; why="webapp.asar is missing or empty"; }
  hdiutil detach "$MNT" >/dev/null 2>&1; rmdir "$MNT" 2>/dev/null
  [ "$ok" = 1 ] || fail "$why"
  echo "    OK: Developer ID, notarized, stapled (DMG + app), webapp.asar present"
fi

"$ROOT/scripts/release/upload-download.sh" "$PLATFORM" "$FILE" "$NOTE" || fail "upload/verification of $NAME failed"
if [ "$PLATFORM" = macos ]; then
  # D69: the page drops the "how to open an unsigned app" note only for the exact verified build
  KEY="${PSST_DL_KEY:-$HOME/psst-keys/psst-dl-upload}"; HOST="${PSST_DL_HOST:-204.168.160.131}"
  SHA="$(shasum -a 256 "$FILE" | cut -d' ' -f1)"
  ssh -i "$KEY" -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=accept-new "psst-dl@$HOST" \
    signed macos "$BUILD" "$SHA" || fail "could not mark b$BUILD as signed on the page"
fi
python3 "$ROOT/scripts/release/check-download-page.py" --desktop || fail "check-download-page.py: the page is behind dist/latest.json"
rm -f "$MARK"
echo "RELEASE COMPLETE: $PLATFORM b$BUILD is on https://app.psst.pro/download, SHA-256 verified"
