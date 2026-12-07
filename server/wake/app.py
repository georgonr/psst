"""PSST verification wake-up (DECISIONS D68).

Matrix never pushes to-device messages, so a phone whose app is closed does not learn that another device of the
same user asks to be verified. nginx mirrors every
    PUT /_matrix/client/*/sendToDevice/m.key.verification.request/<txn>
to this service (the client's request itself goes to Synapse unchanged). For each mirrored request we:

  1. validate the caller's access token with Synapse (/account/whoami) → user id + requesting device,
  2. keep only targets that are the caller's own user (self-verification; never wake other people),
  3. read the user's pushers through the Synapse admin API (token stays on the server),
  4. send one high-priority push through our Sygnal to every psst Android / psst web (Web Push, D76) pusher except
     the requesting device, with the marker room id !psst-verification:<domain>. The psst Android app and the psst
     web service worker show "Žiadosť o overenie — otvorte psst" for it (no message content, nothing else is fetched).

At most one wake per user per WAKE_INTERVAL seconds. Stdlib only.

R-2701 F (DECISIONS D133) — walkie-talkie wake for iPhone (Apple PushToTalk). nginx proxies
    POST /_psst/ptt/register    {"room_id","token","device_id"}  iOS PTChannelManager ephemeral push token
    POST /_psst/ptt/unregister  {"room_id","device_id"}
    POST /_psst/ptt/wake        {"room_id"}                      sent by any client right after taking the floor
here. Every call is checked: valid access token, the caller is joined to the room, and the room is a psst
walkie-talkie room (m.room.create type eu.macet.psst.ptt). A wake sends one APNs "pushtotalk" push (via Sygnal app
PTT_APP_ID) to the registered tokens of the OTHER joined members of that room, payload only
{"psst_ptt":{"room_id","sender"}} — no content. Tokens are never Synapse pushers (Synapse would push every message
to them); they live in PTT_STORE (JSON, 600) and are dropped when Sygnal rejects them or the member left.
"""
import json
import logging
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SYNAPSE = os.environ.get("SYNAPSE_URL", "http://synapse:8008")
SYGNAL = os.environ.get("SYGNAL_URL", "http://sygnal:5000")
DOMAIN = os.environ["SERVER_NAME"]   # Matrix server_name (psst.pro), not the homeserver host
APP_IDS = set(os.environ.get("WAKE_APP_IDS", "eu.macet.psst").split())
TOKEN_FILE = os.environ.get("ADMIN_TOKEN_FILE", "/secrets/admin_token")
WAKE_INTERVAL = int(os.environ.get("WAKE_INTERVAL", "20"))
MARKER_ROOM = f"!psst-verification:{DOMAIN}"
MARKER_EVENT = "$psst_verification_request_" + "0" * 17  # 43 chars like a v4 event id
PTT_APP_ID = os.environ.get("PTT_APP_ID", "eu.macet.psst.ptt")
PTT_STORE = os.environ.get("PTT_STORE", "/data/ptt-tokens.json")
PTT_INTERVAL = float(os.environ.get("PTT_INTERVAL", "1.5"))
PTT_MARKER_EVENT = "$psst_ptt_wake_" + "0" * 29
PTT_TYPE = "eu.macet.psst.ptt"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("psst-wake")
_last: dict[str, float] = {}
_lock = threading.Lock()


def _call(method, url, token=None, body=None, timeout=10):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = token if token.startswith("Bearer ") else f"Bearer {token}"
    req = urllib.request.Request(url, method=method, headers=headers,
                                 data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def wake(auth_header: str, body: bytes):
    try:
        who = _call("GET", f"{SYNAPSE}/_matrix/client/v3/account/whoami", auth_header)
    except urllib.error.HTTPError as e:
        log.info("whoami rejected (%s) — ignored", e.code)
        return
    user, req_device = who["user_id"], who.get("device_id")
    try:
        messages = json.loads(body or b"{}").get("messages", {})
    except ValueError:
        return
    targets = messages.get(user)
    if not targets:
        return  # request to another user (verifying someone else) — never wake other people
    with _lock:
        now = time.monotonic()
        if now - _last.get(user, 0) < WAKE_INTERVAL:
            log.info("wake for %s skipped (rate limit)", _short(user))
            return
        _last[user] = now
    admin = open(TOKEN_FILE).read().strip()
    pushers = _call("GET", f"{SYNAPSE}/_synapse/admin/v1/users/{urllib.parse.quote(user)}/pushers", admin).get("pushers", [])
    devices = []
    for p in pushers:
        if p.get("kind") != "http" or p.get("app_id") not in APP_IDS:
            continue
        if req_device and p.get("device_id") == req_device:
            continue
        if "*" not in targets and p.get("device_id") and p["device_id"] not in targets:
            continue
        data = {k: v for k, v in (p.get("data") or {}).items() if k != "url"}
        devices.append({"app_id": p["app_id"], "pushkey": p["pushkey"], "pushkey_ts": p.get("ts", 0), "data": data})
    if not devices:
        log.info("wake for %s: no psst Android/web pusher", _short(user))
        return
    note = {"notification": {
        "event_id": MARKER_EVENT, "room_id": MARKER_ROOM, "type": "m.key.verification.request",
        "sender": user, "prio": "high", "counts": {"unread": 0}, "devices": devices}}
    try:
        res = _call("POST", f"{SYGNAL}/_matrix/push/v1/notify", body=note)
        log.info("wake for %s: %d device(s), rejected=%d", _short(user), len(devices), len(res.get("rejected", [])))
    except Exception as e:  # noqa: BLE001 — best effort, the verification itself is unaffected
        log.warning("wake for %s failed: %s", _short(user), e)


# --- walkie-talkie (R-2701 F) -------------------------------------------------------------------------------------
_ptt_lock = threading.Lock()
_ptt_last: dict[tuple, float] = {}
_ptt_rooms: dict[str, tuple] = {}   # room_id → (is_ptt, checked_at)


def _ptt_load() -> dict:
    try:
        with open(PTT_STORE) as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _ptt_save(data: dict) -> None:
    tmp = PTT_STORE + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)
    os.replace(tmp, PTT_STORE)


def _is_ptt_room(room_id: str, admin: str) -> bool:
    cached = _ptt_rooms.get(room_id)
    if cached and time.monotonic() - cached[1] < 3600:
        return cached[0]
    try:
        state = _call("GET", f"{SYNAPSE}/_synapse/admin/v1/rooms/{urllib.parse.quote(room_id)}/state", admin).get("state", [])
    except urllib.error.HTTPError:
        return False  # unknown room
    ok = any(ev.get("type") == "m.room.create" and (ev.get("content") or {}).get("type") == PTT_TYPE for ev in state)
    _ptt_rooms[room_id] = (ok, time.monotonic())
    return ok


def _joined(room_id: str, admin: str) -> set:
    return set(_call("GET", f"{SYNAPSE}/_synapse/admin/v1/rooms/{urllib.parse.quote(room_id)}/members", admin)
               .get("members", []))


def ptt(action: str, auth_header: str, body: bytes) -> int:
    try:
        req = json.loads(body or b"{}")
    except ValueError:
        return 400
    room_id = req.get("room_id")
    if not isinstance(room_id, str) or not room_id.startswith("!") or len(room_id) > 255:
        return 400
    try:
        who = _call("GET", f"{SYNAPSE}/_matrix/client/v3/account/whoami", auth_header)
    except urllib.error.HTTPError:
        return 401
    user, device = who["user_id"], who.get("device_id") or ""
    admin = open(TOKEN_FILE).read().strip()
    if not _is_ptt_room(room_id, admin):
        return 404
    members = _joined(room_id, admin)
    if action == "unregister":
        with _ptt_lock:
            data = _ptt_load()
            if data.get(room_id, {}).pop(f"{user}|{device}", None) is not None:
                _ptt_save(data)
        return 204
    if user not in members:
        return 403
    if action == "register":
        token = req.get("token")
        if not isinstance(token, str) or not (16 <= len(token) <= 200) or not all(c in "0123456789abcdefABCDEF" for c in token):
            return 400
        with _ptt_lock:
            data = _ptt_load()
            room = data.setdefault(room_id, {})
            room[f"{user}|{device}"] = token.lower()
            if sum(len(r) for r in data.values()) > 20000:
                return 507
            _ptt_save(data)
        log.info("ptt register %s in %s", _short(user), room_id[:6] + "…")
        return 204
    # wake
    with _ptt_lock:
        now = time.monotonic()
        if now - _ptt_last.get((room_id, user), 0) < PTT_INTERVAL:
            return 429
        _ptt_last[(room_id, user)] = now
        data = _ptt_load()
        room = data.get(room_id, {})
        gone = [k for k in room if k.split("|", 1)[0] not in members]
        for k in gone:
            room.pop(k)
        if gone:
            _ptt_save(data)
        targets = [(k, t) for k, t in room.items() if k.split("|", 1)[0] != user]
    if not targets:
        return 204
    devices = [{"app_id": PTT_APP_ID, "pushkey": t, "pushkey_ts": 0,
                "data": {"format": "event_id_only", "default_payload": {"psst_ptt": {"room_id": room_id, "sender": user}}}}
               for _, t in targets]
    note = {"notification": {"event_id": PTT_MARKER_EVENT, "room_id": room_id, "type": "eu.macet.psst.ptt_floor",
                             "sender": user, "prio": "high", "counts": {"unread": 0}, "devices": devices}}
    try:
        res = _call("POST", f"{SYGNAL}/_matrix/push/v1/notify", body=note)
        rejected = set(res.get("rejected", []))
        if rejected:
            with _ptt_lock:
                data = _ptt_load()
                room = data.get(room_id, {})
                for k in [k for k, t in room.items() if t in rejected]:
                    room.pop(k)
                _ptt_save(data)
        log.info("ptt wake by %s: %d device(s), rejected=%d", _short(user), len(devices), len(rejected))
    except Exception as e:  # noqa: BLE001 — best effort; the walkie-talkie itself works without the wake
        log.warning("ptt wake failed: %s", e)
    return 204


def _short(user: str) -> str:
    # logs: no full user ids
    return user[:4] + "…"


class Handler(BaseHTTPRequestHandler):
    def do_PUT(self):
        length = min(int(self.headers.get("Content-Length") or 0), 65536)
        body = self.rfile.read(length)
        auth = self.headers.get("Authorization", "")
        if self.command == "POST" and self.path.startswith("/_psst/ptt/"):
            action = self.path[len("/_psst/ptt/"):].split("?")[0]
            code = 404
            if action in ("register", "unregister", "wake") and auth:
                try:
                    code = ptt(action, auth, body)
                except Exception as e:  # noqa: BLE001
                    log.warning("ptt %s error: %s", action, e)
                    code = 500
            elif action in ("register", "unregister", "wake"):
                code = 401
            self.send_response(code)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(204)
        self.end_headers()
        if auth and "/sendToDevice/m.key.verification.request/" in self.path:
            threading.Thread(target=self._safe, args=(auth, body), daemon=True).start()

    do_POST = do_PUT

    def do_GET(self):
        self.send_response(200 if self.path == "/healthz" else 404)
        self.end_headers()

    @staticmethod
    def _safe(auth, body):
        try:
            wake(auth, body)
        except Exception as e:  # noqa: BLE001
            log.warning("wake error: %s", e)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    log.info("psst-wake listening on :8080 (apps: %s)", " ".join(sorted(APP_IDS)))
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
