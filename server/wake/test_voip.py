"""R-2701-IOS2: walkie invite + calls ringing through PushKit (D151/D152). Stdlib only: python3 test_voip.py"""
import base64, json, os, sys, tempfile, time, urllib.error
os.environ["SERVER_NAME"]="psst.pro"; d=tempfile.mkdtemp()
os.environ["PTT_STORE"]=d+"/p.json"; os.environ["VOIP_STORE"]=d+"/v.json"
tok=d+"/admin"; open(tok,"w").write("adm"); os.environ["ADMIN_TOKEN_FILE"]=tok; os.environ["PTT_INTERVAL"]="0"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import app
users={"Bearer A":("@a:psst.pro","DA"),"Bearer B":("@b:psst.pro","DB"),"Bearer C":("@c:psst.pro","DC")}
sent=[]; state={}; members={}
pushers={"@b:psst.pro":[{"kind":"http","app_id":"eu.macet.psst.ios.prod","pushkey":"QkI=","ts":1,
          "data":{"url":"https://x/notify","format":"event_id_only","default_payload":{"aps":{"mutable-content":1}}}}],
         "@c:psst.pro":[{"kind":"http","app_id":"eu.macet.psst","pushkey":"fcm","data":{}}]}
def call(m,url,token=None,body=None,timeout=10):
    if url.endswith("/whoami"):
        if token not in users: raise urllib.error.HTTPError(url,401,"",{},None)
        u,dv=users[token]; return {"user_id":u,"device_id":dv}
    if "/pushers" in url:
        return {"pushers":pushers.get(url.split("/users/")[1].split("/")[0].replace("%40","@").replace("%3A",":"),[])}
    if "/displayname" in url: return {"displayname":"Anna"}
    room=[k for k in members if k.replace("!","%21").replace(":","%3A") in url or k in url]
    if url.endswith("/state"): return {"state":state.get(room[0],[]) if room else []}
    if url.endswith("/members"): return {"members":members[room[0]]}
    if url.endswith("/notify"): sent.append(body); return {"rejected":[]}
    raise AssertionError(url)
app._call=call
P="!ptt:psst.pro"; DM="!dm:psst.pro"; G="!grp:psst.pro"
members[P]=["@a:psst.pro","@b:psst.pro","@c:psst.pro"]; members[DM]=["@a:psst.pro","@b:psst.pro"]
members[G]=["@a:psst.pro","@b:psst.pro","@c:psst.pro"]
state[P]=[{"type":"m.room.create","content":{"type":"eu.macet.psst.ptt"}},
          {"type":"m.room.join_rules","state_key":"","content":{"join_rule":"restricted","allow":[{"type":"m.room_membership","room_id":G}]}}]
state[DM]=[{"type":"m.room.create","content":{}}]; state[G]=[{"type":"m.room.create","content":{}}]
ptt=lambda a,t,b: app.ptt(a,t,json.dumps(b).encode())
# walkie invite: B and C have no PushToTalk token; only B has a psst iPhone pusher → one alert push to B, once
assert ptt("register","Bearer A",{"room_id":P,"token":"ab"*16})==204
assert ptt("wake","Bearer A",{"room_id":P})==204
inv=[n for n in sent if n["notification"]["type"]=="eu.macet.psst.ptt_invite"]
assert len(inv)==1 and len(inv[0]["notification"]["devices"])==2, sent   # iPhone + Android (A-PUSH)
dev=inv[0]["notification"]["devices"][0]
assert inv[0]["notification"]["devices"][1]["app_id"]=="eu.macet.psst"
assert dev["pushkey"]=="QkI=" and "url" not in dev["data"]
assert dev["data"]["default_payload"]=={"aps":{"mutable-content":1},"psst_ptt_invite":{"room_id":P,"sender":"@a:psst.pro","parent_room_id":G}}
assert ptt("wake","Bearer A",{"room_id":P})==204
assert len([n for n in sent if n["notification"]["type"]=="eu.macet.psst.ptt_invite"])==1   # rate limited
# VoIP register
v=lambda a,t,b: app.voip(a,t,json.dumps(b).encode())
assert v("register","Bearer B",{"token":"12"*32})==204
assert v("register","Bearer B",{"token":"zz"})==400 and v("register","Bearer X",{"token":"12"*32})==401
assert oct(os.stat(os.environ["VOIP_STORE"]).st_mode & 0o777)=="0o600"
def member(room,token,content):
    sent.clear(); app.call_member(token,f"/_matrix/client/v3/rooms/{room.replace('!','%21').replace(':','%3A')}/state/org.matrix.msc3401.call.member/_x",json.dumps(content).encode())
    return [n for n in sent if n["notification"]["type"]=="eu.macet.psst.voip_ring"]
join={"application":"m.call","call_id":"","m.call.intent":"audio","expires":14400000}
r=member(DM,"Bearer A",join)
assert len(r)==1, sent
d0=r[0]["notification"]["devices"][0]
assert d0["app_id"]=="eu.macet.psst.voip" and base64.b64decode(d0["pushkey"]).hex()=="12"*32
ring=d0["data"]["default_payload"]["psst_voip"]
assert ring["room_id"]==DM and ring["sender"]=="@a:psst.pro" and ring["receiver"]=="@b:psst.pro" and ring["intent"]=="audio"
assert ring["caller_name"]=="Anna" and ring["expires_ms"]>time.time()*1000
assert member(DM,"Bearer A",join)==[]                                   # duplicate PUT within RING_DEDUP
now=int(time.time()*1000)
state[DM].append({"type":"org.matrix.msc3401.call.member","sender":"@a:psst.pro","origin_server_ts":now,"content":join})
assert member(DM,"Bearer B",join)==[]                                   # B answers: A is already in the call
assert member(DM,"Bearer C",{})==[]                                     # leaving never rings
assert member(P,"Bearer C",join)==[]                                    # walkie room never rings
assert member(G,"Bearer C",join)==[]                                    # group room never rings
app._ring_last.clear(); state[DM]=[{"type":"org.matrix.msc3401.call.member","sender":"@b:psst.pro","origin_server_ts":now-5*3600*1000,"content":join}]
assert len(member(DM,"Bearer A",join))==1                               # B's stale (expired) membership does not block
assert v("unregister","Bearer B",{})==204
app._ring_last.clear(); state[DM]=[]
assert member(DM,"Bearer A",join)==[]                                   # no VoIP token → nothing sent
print("all ok")
