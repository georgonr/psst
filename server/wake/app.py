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

R-2701-IOS2 (DECISIONS D150–D152):
  * Sygnal's APNs pushkin base64-decodes every pushkey (apnspushkin: b64decode(pushkey).hex()). The iPhone sends its
    PushToTalk token in hex, so it is stored in hex and converted to base64 only when handed to Sygnal — before this
    every walkie wake ended in APNs 400 BadDeviceToken and the token was dropped (D150).
  * POST /_psst/ptt/members {"room_id"} → {"connected": [...]}: who has the walkie joined on an iPhone (a registered
    PushToTalk token); members only.
  * A wake also invites joined members WITHOUT a PushToTalk token: one alert push through their psst iPhone pusher
    (eu.macet.psst.ios.*) with {"psst_ptt_invite": {"room_id","sender"}}; the NSE shows „X ťa volá na vysielačku“
    with „Pripojiť“. At most once per member and walkie room per PTT_INVITE_INTERVAL seconds.
  * Calls ring through PushKit (D151): the iPhone app registers its VoIP token (POST /_psst/voip/register
    {"token"} / unregister). nginx mirrors every PUT of org.matrix.msc3401.call.member state here; when a member
    starts a call (non-empty membership, room is not a walkie room, exactly two joined members, nobody else in the
    call yet, not the same caller within RING_DEDUP s) the other member's registered VoIP tokens get one APNs
    "voip" push (Sygnal app VOIP_APP_ID) {"psst_voip": {"room_id","sender","caller_name","intent","expires_ms"}};
    the app reports it to CallKit at once. No message content; the caller's display name is the only personal data.
"""
import base64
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
PTT_INVITE_EVENT = "$psst_ptt_invite_" + "0" * 27
PTT_INVITE_INTERVAL = float(os.environ.get("PTT_INVITE_INTERVAL", "600"))
ANDROID_APP_IDS = set(os.environ.get("ANDROID_PTT_APP_IDS", "eu.macet.psst").split())   # A-PUSH: walkie invite/wake
IOS_ALERT_APP_IDS = set(os.environ.get("IOS_ALERT_APP_IDS", "eu.macet.psst.ios.prod eu.macet.psst.ios.dev").split())
VOIP_APP_ID = os.environ.get("VOIP_APP_ID", "eu.macet.psst.voip")
VOIP_STORE = os.environ.get("VOIP_STORE", "/data/voip-tokens.json")
VOIP_RING_SECONDS = int(os.environ.get("VOIP_RING_SECONDS", "45"))
RING_DEDUP = float(os.environ.get("RING_DEDUP", "60"))
VOIP_MARKER_EVENT = "$psst_voip_ring_" + "0" * 28
CALL_MEMBER = "org.matrix.msc3401.call.member"
# psst push (A-PUSH, D156): Matrix push gateway for the Android app without Google services (UnifiedPush over ntfy)
UP_BASE = os.environ.get("UP_BASE", "").rstrip("/")          # https://chat.psst.pro/_psst/up
NTFY_URL = os.environ.get("NTFY_URL", "http://ntfy:80").rstrip("/")
UP_TOPIC_RE = __import__("re").compile(r"^up[A-Za-z0-9]{10,64}$")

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
        data = dict(p.get("data") or {})   # url kept (Sygnal ignores it; _notify drops it for Sygnal)
        devices.append({"app_id": p["app_id"], "pushkey": p["pushkey"], "pushkey_ts": p.get("ts", 0), "data": data})
    if not devices:
        log.info("wake for %s: no psst Android/web pusher", _short(user))
        return
    note = {"notification": {
        "event_id": MARKER_EVENT, "room_id": MARKER_ROOM, "type": "m.key.verification.request",
        "sender": user, "prio": "high", "counts": {"unread": 0}, "devices": devices}}
    try:
        res = _notify(note)
        log.info("wake for %s: %d device(s), rejected=%d", _short(user), len(devices), len(res.get("rejected", [])))
    except Exception as e:  # noqa: BLE001 — best effort, the verification itself is unaffected
        log.warning("wake for %s failed: %s", _short(user), e)


# --- walkie-talkie (R-2701 F) -------------------------------------------------------------------------------------
_ptt_lock = threading.Lock()
_ptt_last: dict[tuple, float] = {}
_ptt_rooms: dict[str, tuple] = {}   # room_id → (is_ptt, checked_at)
_ptt_parent: dict[str, str] = {}    # PTT room_id → walkie (parent) room_id, from its restricted join rule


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


def _b64(token_hex: str) -> str:
    """Sygnal's APNs pushkin expects base64 pushkeys (it base64-decodes them); the store keeps the app's hex."""
    return base64.b64encode(bytes.fromhex(token_hex)).decode()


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
    if ok:
        # the walkie room: the PTT room is restricted to its parent's members (join_rules allow room_membership)
        for ev in state:
            if ev.get("type") == "m.room.join_rules" and ev.get("state_key") == "":
                allow = (ev.get("content") or {}).get("allow") or []
                parents = [a.get("room_id") for a in allow if isinstance(a, dict) and isinstance(a.get("room_id"), str)]
                if parents:
                    _ptt_parent[room_id] = parents[0]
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
    if action == "members":
        with _ptt_lock:
            room = _ptt_load().get(room_id, {})
        connected = sorted({k.split("|", 1)[0] for k in room if k.split("|", 1)[0] in members})
        return 200, {"connected": connected}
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
        with_token = {k.split("|", 1)[0] for k in room}
    _ptt_invite(room_id, user, members - with_token - {user}, admin)
    if not targets:
        return 204
    devices = [{"app_id": PTT_APP_ID, "pushkey": _b64(t), "pushkey_ts": 0,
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
                for k in [k for k, t in room.items() if _b64(t) in rejected or t in rejected]:
                    room.pop(k)
                _ptt_save(data)
        log.info("ptt wake by %s: %d device(s), rejected=%d", _short(user), len(devices), len(rejected))
    except Exception as e:  # noqa: BLE001 — best effort; the walkie-talkie itself works without the wake
        log.warning("ptt wake failed: %s", e)
    return 204


_invite_last: dict[tuple, float] = {}


def _ios_pushers(user: str, admin: str) -> list:
    pushers = _call("GET", f"{SYNAPSE}/_synapse/admin/v1/users/{urllib.parse.quote(user)}/pushers", admin).get("pushers", [])
    return [p for p in pushers if p.get("kind") == "http" and (p.get("app_id") in IOS_ALERT_APP_IDS
                                                                 or p.get("app_id") in ANDROID_APP_IDS)]


def _ptt_invite(room_id: str, sender: str, users: set, admin: str) -> None:
    """Members of the walkie room who have not joined it on an iPhone: „X ťa volá na vysielačku“ (NSE, Pripojiť)."""
    now = time.monotonic()
    devices = []
    for target in sorted(users):
        with _ptt_lock:
            if now - _invite_last.get((room_id, target), -1e9) < PTT_INVITE_INTERVAL:
                continue
        try:
            pushers = _ios_pushers(target, admin)
        except Exception as e:  # noqa: BLE001
            log.warning("ptt invite: pushers of %s unreadable: %s", _short(target), e)
            continue
        if not pushers:
            continue
        with _ptt_lock:
            _invite_last[(room_id, target)] = now
        for p in pushers:
            data = dict(p.get("data") or {})
            payload = dict(data.get("default_payload") or {})
            payload["psst_ptt_invite"] = {"room_id": room_id, "sender": sender}
            if _ptt_parent.get(room_id):
                payload["psst_ptt_invite"]["parent_room_id"] = _ptt_parent[room_id]   # the app opens this walkie room
            data["default_payload"] = payload
            devices.append({"app_id": p["app_id"], "pushkey": p["pushkey"], "pushkey_ts": p.get("ts", 0), "data": data})
    if not devices:
        return
    note = {"notification": {"event_id": PTT_INVITE_EVENT, "room_id": room_id, "type": "eu.macet.psst.ptt_invite",
                             "sender": sender, "prio": "high", "counts": {"unread": 0}, "devices": devices}}
    try:
        res = _notify(note)
        log.info("ptt invite by %s: %d device(s), rejected=%d", _short(sender), len(devices), len(res.get("rejected", [])))
    except Exception as e:  # noqa: BLE001
        log.warning("ptt invite failed: %s", e)


# --- calls ring through PushKit (R-2701-IOS2, D151) -----------------------------------------------------------------
_voip_lock = threading.Lock()
_ring_last: dict[tuple, float] = {}


def _voip_load() -> dict:
    try:
        with open(VOIP_STORE) as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _voip_save(data: dict) -> None:
    tmp = VOIP_STORE + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)
    os.replace(tmp, VOIP_STORE)


def voip(action: str, auth_header: str, body: bytes) -> int:
    try:
        req = json.loads(body or b"{}")
    except ValueError:
        return 400
    try:
        who = _call("GET", f"{SYNAPSE}/_matrix/client/v3/account/whoami", auth_header)
    except urllib.error.HTTPError:
        return 401
    key = f"{who['user_id']}|{who.get('device_id') or ''}"
    with _voip_lock:
        data = _voip_load()
        if action == "unregister":
            if data.pop(key, None) is not None:
                _voip_save(data)
            return 204
        token = req.get("token")
        if not isinstance(token, str) or not (16 <= len(token) <= 200) or not all(c in "0123456789abcdefABCDEF" for c in token):
            return 400
        data[key] = token.lower()
        if len(data) > 20000:
            return 507
        _voip_save(data)
    log.info("voip register %s", _short(who["user_id"]))
    return 204


def _active_member(ev: dict, now_ms: int) -> bool:
    content = ev.get("content") or {}
    if not content or content.get("application") not in (None, "m.call"):
        return False
    if "memberships" in content:   # the oldest format: a list per user
        return bool(content["memberships"])
    expires = content.get("expires", 4 * 3600 * 1000)
    created = content.get("created_ts") or ev.get("origin_server_ts") or now_ms
    return created + expires > now_ms


def call_member(auth_header: str, path: str, body: bytes) -> None:
    """Mirror of PUT /rooms/<room>/state/org.matrix.msc3401.call.member/<state_key>: rings the other member of a DM."""
    try:
        parts = urllib.parse.urlsplit(path).path.split("/")
        room_id = urllib.parse.unquote(parts[parts.index("rooms") + 1])
        content = json.loads(body or b"{}")
    except (ValueError, IndexError):
        return
    if not isinstance(content, dict) or not content or content.get("application", "m.call") != "m.call":
        return   # leaving, or not a call
    try:
        who = _call("GET", f"{SYNAPSE}/_matrix/client/v3/account/whoami", auth_header)
    except urllib.error.HTTPError:
        return
    caller = who["user_id"]
    with _voip_lock:
        now = time.monotonic()
        if now - _ring_last.get((room_id, caller), -1e9) < RING_DEDUP:
            return
        _ring_last[(room_id, caller)] = now
    admin = open(TOKEN_FILE).read().strip()
    if _is_ptt_room(room_id, admin):
        return   # the walkie-talkie never rings
    members = _joined(room_id, admin)
    if len(members) != 2 or caller not in members:
        return   # only one-to-one calls ring (as Element Call does)
    callee = next(iter(members - {caller}))
    state = _call("GET", f"{SYNAPSE}/_synapse/admin/v1/rooms/{urllib.parse.quote(room_id)}/state", admin).get("state", [])
    now_ms = int(time.time() * 1000)
    if any(ev.get("type") == CALL_MEMBER and ev.get("sender") != caller and _active_member(ev, now_ms) for ev in state):
        log.info("call member by %s joins a running call — no ring", _short(caller))
        return
    with _voip_lock:
        tokens = {k: t for k, t in _voip_load().items() if k.split("|", 1)[0] == callee}
    if not tokens:
        return
    name = caller.split(":", 1)[0].lstrip("@")
    try:
        prof = _call("GET", f"{SYNAPSE}/_matrix/client/v3/profile/{urllib.parse.quote(caller)}/displayname", admin)
        name = prof.get("displayname") or name
    except Exception:  # noqa: BLE001
        pass
    intent = content.get("m.call.intent") if content.get("m.call.intent") in ("audio", "video") else "video"
    ring = {"room_id": room_id, "sender": caller, "caller_name": name[:64], "intent": intent, "receiver": callee,
            "call_id": f"{room_id}|{caller}|{now_ms}", "expires_ms": now_ms + VOIP_RING_SECONDS * 1000}
    devices = [{"app_id": VOIP_APP_ID, "pushkey": _b64(t), "pushkey_ts": 0,
                "data": {"format": "event_id_only", "default_payload": {"psst_voip": ring}}} for t in tokens.values()]
    note = {"notification": {"event_id": VOIP_MARKER_EVENT, "room_id": room_id, "type": "eu.macet.psst.voip_ring",
                             "sender": caller, "prio": "high", "counts": {"unread": 0}, "devices": devices}}
    try:
        res = _call("POST", f"{SYGNAL}/_matrix/push/v1/notify", body=note)
        rejected = set(res.get("rejected", []))
        if rejected:
            with _voip_lock:
                data = _voip_load()
                for k in [k for k, t in data.items() if _b64(t) in rejected]:
                    data.pop(k)
                _voip_save(data)
        log.info("voip ring by %s: %d device(s), rejected=%d", _short(caller), len(devices), len(rejected))
    except Exception as e:  # noqa: BLE001 — best effort; the call itself is unaffected
        log.warning("voip ring failed: %s", e)


# --- psst push: Matrix push gateway → ntfy (A-PUSH, D156) ---------------------------------------------------------
def _up_topic(pushkey: str):
    if not UP_BASE or not isinstance(pushkey, str) or not pushkey.startswith(UP_BASE + "/"):
        return None
    topic = pushkey[len(UP_BASE) + 1:].split("?", 1)[0]
    return topic if UP_TOPIC_RE.match(topic) else None


def _ntfy_publish(topic: str, body: bytes) -> bool:
    req = urllib.request.Request(f"{NTFY_URL}/{topic}", data=body, method="POST",
                                 headers={"Content-Type": "application/json", "X-Priority": "5"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return 200 <= r.status < 300
    except Exception as e:  # noqa: BLE001
        log.warning("up publish failed: %s", e)
        return False


UP_FAKE_EVENT = "$THIS_IS_A_FAKE_EVENT_ID"   # diagnostika upozornení v aplikácii (loopback test)
_up_test_last: dict = {}


def up_gateway(method: str, body: bytes, internal: bool = True):
    """POST {UP_BASE}/_matrix/push/v1/notify — the Matrix push gateway API; each device's pushkey is
    {UP_BASE}/<topic>, the whole notification goes to that ntfy topic (what a UnifiedPush gateway delivers)."""
    if method == "GET":
        return 200, {"unifiedpush": {"gateway": "matrix"}}
    try:
        note = json.loads(body or b"{}")["notification"]
        devices = note["devices"]
    except (ValueError, KeyError, TypeError):
        return 400, {"errcode": "M_BAD_JSON", "error": "notification.devices required"}
    if not internal:
        # zvonka len testovací push z diagnostiky: jedno zariadenie, falošné event_id, max. 1× za 5 s na tému
        if note.get("event_id") != UP_FAKE_EVENT or not isinstance(devices, list) or len(devices) != 1:
            return 403, {"errcode": "M_FORBIDDEN", "error": "only the notification test is allowed from outside"}
        topic = _up_topic(devices[0].get("pushkey"))
        now = time.time()
        if topic and now - _up_test_last.get(topic, 0) < 5:
            return 429, {"errcode": "M_LIMIT_EXCEEDED", "error": "slow down"}
        if topic:
            _up_test_last[topic] = now
            if len(_up_test_last) > 10000:
                _up_test_last.clear()
    rejected = []
    for d in devices if isinstance(devices, list) else []:
        topic = _up_topic(d.get("pushkey"))
        if topic is None:
            rejected.append(d.get("pushkey"))
            continue
        one = dict(note)
        one["devices"] = [d]
        _ntfy_publish(topic, json.dumps({"notification": one}).encode())
    log.info("up gateway: %d device(s), rejected=%d", len(devices), len(rejected))
    return 200, {"rejected": rejected}


def _notify(note: dict) -> dict:
    """Sends a notification built here: psst push devices straight to ntfy, the rest through Sygnal."""
    devices = note["notification"]["devices"]
    # psst push devices are recognised by the pushkey (UP_BASE/<topic>); the pusher's url is the gateway, which may live elsewhere
    up = [d for d in devices if UP_BASE and _up_topic(d.get("pushkey")) is not None]
    rest = [d for d in devices if d not in up]
    rejected = []
    if up:
        sub = {"notification": dict(note["notification"], devices=up)}
        rejected += up_gateway("POST", json.dumps(sub).encode())[1]["rejected"]
    if rest:
        rest = [dict(d, data={k: v for k, v in (d.get("data") or {}).items() if k != "url"}) for d in rest]
        sub = {"notification": dict(note["notification"], devices=rest)}
        rejected += _call("POST", f"{SYGNAL}/_matrix/push/v1/notify", body=sub).get("rejected", [])
    return {"rejected": rejected}


def _short(user: str) -> str:
    # logs: no full user ids
    return user[:4] + "…"


class Handler(BaseHTTPRequestHandler):
    def do_PUT(self):
        length = min(int(self.headers.get("Content-Length") or 0), 65536)
        body = self.rfile.read(length)
        auth = self.headers.get("Authorization", "")
        for prefix, handler, actions in (("/_psst/ptt/", ptt, ("register", "unregister", "wake", "members")),
                                         ("/_psst/voip/", voip, ("register", "unregister"))):
            if self.command == "POST" and self.path.startswith(prefix):
                action = self.path[len(prefix):].split("?")[0]
                code, payload = 404, None
                if action in actions and auth:
                    try:
                        result = handler(action, auth, body)
                        code, payload = result if isinstance(result, tuple) else (result, None)
                    except Exception as e:  # noqa: BLE001
                        log.warning("%s%s error: %s", prefix, action, e)
                        code = 500
                elif action in actions:
                    code = 401
                out = json.dumps(payload).encode() if payload is not None else b""
                self.send_response(code)
                if out:
                    self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                if out:
                    self.wfile.write(out)
                return
        if self.path.split("?")[0].endswith("/_psst/up/_matrix/push/v1/notify"):
            code, payload = up_gateway(self.command, body, self.headers.get("X-Psst-Internal", "1") != "0")
            out = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)
            return
        self.send_response(204)
        self.end_headers()
        if auth and "/sendToDevice/m.key.verification.request/" in self.path:
            threading.Thread(target=self._safe, args=(wake, auth, body), daemon=True).start()
        elif auth and self.command == "PUT" and f"/state/{CALL_MEMBER}/" in self.path:
            threading.Thread(target=self._safe, args=(call_member, auth, self.path, body), daemon=True).start()

    do_POST = do_PUT

    def do_GET(self):
        if self.path.split("?")[0].endswith("/_psst/up/_matrix/push/v1/notify"):
            return self.do_PUT()
        self.send_response(200 if self.path == "/healthz" else 404)
        self.end_headers()

    @staticmethod
    def _safe(fn, *args):
        try:
            fn(*args)
        except Exception as e:  # noqa: BLE001
            log.warning("%s error: %s", fn.__name__, e)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    log.info("psst-wake listening on :8080 (apps: %s)", " ".join(sorted(APP_IDS)))
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
