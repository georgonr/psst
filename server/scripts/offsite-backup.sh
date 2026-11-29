#!/usr/bin/env bash
# PSST (D116): denná šifrovaná záloha mimo servera — restic → Backblaze B2 (S3 API). Beží za chodu, bez odstávky.
# Spúšťa ju systemd timer psst-offsite-backup.timer (03:30 + náhodne do 15 min, scripts/offsite-setup.sh).
#
#   sudo scripts/offsite-backup.sh            záloha + forget/prune (+ v nedeľu restic check)
#   sudo scripts/offsite-backup.sh --check    len restic check
#
# Prístupy (len root, chmod 600, nikdy v gite): /etc/psst-backup/b2.env (kľúč B2 obmedzený na jedno úložisko,
# RESTIC_REPOSITORY) a /etc/psst-backup/restic.pass (heslo repozitára — kópia je u majiteľa v ~/psst-keys;
# BEZ NEHO SA ZÁLOHA NEDÁ OBNOVIŤ). Obnova: docs/OBNOVA.md.
#
# Obsah snapshotu:
#   /var/tmp/psst-offsite/   synapse.dump, mas.dump (pg_dump -Fc za chodu; MAS = účty, relácie, rezervované mená
#                            v policy_data), globals.sql (roly bez hesiel), admin-notes.sqlite (konzistentná kópia)
#   /opt/psst/server         compose, .env, secrets/ (podpisové kľúče MAS, APNs/FCM, admin), data/synapse (media store
#                            + podpisový kľúč Synapse), data/config (nginx vhosty, synapse, mas, livekit, coturn…),
#                            data/admin, data/certbot/conf (certifikáty), app/ (web), downloads/, www/, mas/, skripty
#                            BEZ data/postgres (živé súbory DB — namiesto nich dumpy) a backups/ (lokálne zálohy)
#   /opt/psst/archive-macet-final, /etc/cron.d/psst, systemd jednotky psst-offsite-backup.*
# Uchovanie: --keep-daily 10 --keep-weekly 4. Stav poslednej zálohy: data/admin/offsite-backup.json (/admin).
set -Eeuo pipefail
SERVER_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CONF="${PSST_BACKUP_CONF:-/etc/psst-backup}"      # premenné len na testy
STAGE=/var/tmp/psst-offsite
STATUS="${PSST_BACKUP_STATUS:-$SERVER_DIR/data/admin/offsite-backup.json}"
MODE="${1:-backup}"
cd "$SERVER_DIR"
umask 077
[ "$(id -u)" = 0 ] || { echo "spustite ako root" >&2; exit 1; }
[ -s "$CONF/b2.env" ] && [ -s "$CONF/restic.pass" ] || { echo "chýba $CONF/b2.env alebo $CONF/restic.pass" >&2; exit 1; }
set -a; . "$CONF/b2.env"; set +a
export RESTIC_PASSWORD_FILE="$CONF/restic.pass" RESTIC_CACHE_DIR=/var/cache/restic-psst
exec 9>/run/psst-offsite-backup.lock
flock -n 9 || { echo "záloha už beží" >&2; exit 1; }

COMPOSE=(docker compose)   # ako lib.sh: profily a súbory berie docker compose z .env v tomto adresári
START=$(date +%s)
STEP="príprava"

status() {   # status <ok:true|false> <chyba> [extra JSON]
  local extra="${3:-}"; [ -n "$extra" ] || extra='{}'
  python3 - "$STATUS" "$1" "$2" "$extra" "$START" <<'PY'
import json, os, sys, time, datetime as dt
path, ok, err, extra, start = sys.argv[1:]
old = {}
try:
    old = json.load(open(path))
except Exception:
    pass
extra = json.loads(extra)
if set(extra) == {"check"} and ok == "true" and old:   # len týždenný check (--check): údaje zálohy ostávajú
    rec = dict(old, check=extra["check"])
else:
    rec = {"finished_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "ok": ok == "true",
           "error": err or None, "duration_s": int(time.time()) - int(start)}
    rec.update(extra)
if "check" not in rec and "check" in old:          # posledný týždenný check sa prenáša
    rec["check"] = old["check"]
if not rec["ok"] and "last_ok" in old:
    rec["last_ok"] = old["last_ok"]
if rec["ok"] and "snapshot" in rec:
    rec["last_ok"] = {k: rec[k] for k in ("finished_at", "snapshot", "total_bytes", "added_bytes") if k in rec}
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(rec, f, ensure_ascii=False, indent=1)
os.chown(tmp, 10001, 10001)        # kontajner admin (UID 10001) číta data/admin
os.chmod(tmp, 0o640)
os.replace(tmp, path)
PY
}
trap 'rc=$?; status false "krok „$STEP“ zlyhal (kód $rc)"; rm -rf "$STAGE"; exit $rc' ERR

run_check() {
  STEP="restic check"
  local t0=$(date +%s)
  restic check >/dev/null
  CHECK_JSON=$(printf '{"check":{"at":"%s","ok":true,"duration_s":%d}}' "$(date -u +%FT%TZ)" $(( $(date +%s) - t0 )))
}

if [ "$MODE" = "--check" ]; then
  run_check; status true "" "$CHECK_JSON"; echo "restic check OK"; exit 0
fi

STEP="init repozitára"
restic cat config >/dev/null 2>&1 || restic init

STEP="pg_dump"
rm -rf "$STAGE"; mkdir -p "$STAGE"
"${COMPOSE[@]}" exec -T postgres pg_dump -U synapse -Fc synapse </dev/null > "$STAGE/synapse.dump"
"${COMPOSE[@]}" exec -T postgres pg_dump -U synapse -Fc mas </dev/null > "$STAGE/mas.dump"
"${COMPOSE[@]}" exec -T postgres pg_dumpall -U synapse --globals-only --no-role-passwords </dev/null > "$STAGE/globals.sql"
for f in synapse.dump mas.dump; do [ "$(stat -c %s "$STAGE/$f")" -gt 10000 ] || { echo "$f je podozrivo malý" >&2; false; }; done

STEP="kópia administrácie"
if "${COMPOSE[@]}" ps -q admin | grep -q .; then
  "${COMPOSE[@]}" exec -T admin python -c "import sqlite3;s=sqlite3.connect('/data/notes.sqlite');d=sqlite3.connect('/tmp/notes-backup.sqlite');s.backup(d);d.close()" </dev/null
  "${COMPOSE[@]}" exec -T admin sh -c 'cat /tmp/notes-backup.sqlite; rm -f /tmp/notes-backup.sqlite' </dev/null > "$STAGE/admin-notes.sqlite"
fi
cat > "$STAGE/README.txt" <<TXT
psst záloha $(date -u +%FT%TZ), server $(hostname). Obnova: docs/OBNOVA.md v repozitári psst.
synapse.dump / mas.dump: pg_restore -d <db>; globals.sql: roly (heslá doplní deploy.sh zo secrets/.env).
TXT

STEP="restic backup"
PATHS=("$STAGE" "$SERVER_DIR" /opt/psst/archive-macet-final /etc/cron.d/psst)
for u in /etc/systemd/system/psst-offsite-backup.service /etc/systemd/system/psst-offsite-backup.timer; do
  [ -e "$u" ] && PATHS+=("$u")
done
SUMMARY=$(restic backup --json --tag psst --host ubuntu-tt --one-file-system \
  --exclude "$SERVER_DIR/data/postgres" --exclude "$SERVER_DIR/backups" \
  --exclude '__pycache__' --exclude '*.log' --exclude '*.tmp' \
  "${PATHS[@]}" | grep '"message_type":"summary"' | tail -1)
[ -n "$SUMMARY" ] || { echo "restic backup bez súhrnu" >&2; false; }

STEP="forget --prune"
restic forget --tag psst --host ubuntu-tt --keep-daily 10 --keep-weekly 4 --prune >/dev/null

CHECK_JSON='{}'
[ "$(date +%u)" = 7 ] && run_check

STEP="štatistika"
REPO_BYTES=$(restic stats --mode raw-data --json | python3 -c 'import json,sys;print(json.load(sys.stdin).get("total_size",0))')
SNAPS=$(restic snapshots --tag psst --json | python3 -c 'import json,sys;print(len(json.load(sys.stdin)))')
EXTRA=$(python3 - "$SUMMARY" "$REPO_BYTES" "$SNAPS" "$CHECK_JSON" <<'PY'
import json, sys
s = json.loads(sys.argv[1]); c = json.loads(sys.argv[4])
out = {"snapshot": s.get("snapshot_id", "")[:8], "total_bytes": s.get("total_bytes_processed"),
       "total_files": s.get("total_files_processed"), "added_bytes": s.get("data_added_packed", s.get("data_added")),
       "repo_bytes": int(sys.argv[2]), "snapshots": int(sys.argv[3])}
out.update(c)
print(json.dumps(out))
PY
)
rm -rf "$STAGE"
STEP="zápis stavu"
status true "" "$EXTRA"
echo "OK $EXTRA"
