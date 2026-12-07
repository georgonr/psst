#!/usr/bin/env bash
# PSST (D136): empty the Android test channel of https://app.psst.pro/download when the stable channel has passed it
# (the test channel must never offer an older build than stable). The page then shows "Zatiaľ žiadna testovacia
# verzia"; the server moves the test files to downloads/archive/, locally they go to dist/archive/test-android/.
# Also empties release/latest-test.json and the "test-android" entry of dist/latest.json, then runs the page check.
#
#   scripts/release/clear-test-channel.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
HOST="${PSST_DL_HOST:-204.168.160.131}"
KEY="${PSST_DL_KEY:-$HOME/psst-keys/psst-dl-upload}"
ssh -i "$KEY" -o IdentitiesOnly=yes -o BatchMode=yes "psst-dl@$HOST" clear-test
python3 - "$ROOT" <<'PY'
import json, shutil, sys
from pathlib import Path
root = Path(sys.argv[1]); dist = root / "dist"
state_p = dist / "latest.json"
if state_p.exists():
    state = json.loads(state_p.read_text())
    if state.pop("test-android", None) is not None:
        state_p.write_text(json.dumps(state, indent=1, ensure_ascii=False))
        sys.path.insert(0, str(root / "scripts/release")); import publish
        (dist / "LATEST.md").write_text(publish.render(state))
src = dist / "test-android"; arch = dist / "archive" / "test-android"
if src.is_dir():
    arch.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.name != "SHA256SUMS" and not f.name.startswith("."):
            shutil.move(str(f), str(arch / f.name)); print(f"archived  {f.name} -> dist/archive/test-android/")
    (src / "SHA256SUMS").unlink(missing_ok=True)
(root / "release" / "latest-test.json").write_text("{}\n")
print("local test channel cleared (release/latest-test.json = {})")
PY
python3 "$ROOT/scripts/release/check-download-page.py" --android
