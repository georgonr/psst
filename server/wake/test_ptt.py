import json, os, sys, tempfile, urllib.error
os.environ["SERVER_NAME"]="psst.pro"; d=tempfile.mkdtemp(); os.environ["PTT_STORE"]=d+"/s.json"
tok=d+"/admin"; open(tok,"w").write("adm"); os.environ["ADMIN_TOKEN_FILE"]=tok; os.environ["PTT_INTERVAL"]="0"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import app
users={"Bearer A":("@a:psst.pro","DA"),"Bearer B":("@b:psst.pro","DB"),"Bearer C":("@c:psst.pro","DC")}
sent=[]
def call(m,url,token=None,body=None,timeout=10):
    if url.endswith("/whoami"):
        if token not in users: raise urllib.error.HTTPError(url,401,"",{},None)
        u,dv=users[token]; return {"user_id":u,"device_id":dv}
    if url.endswith("/state") and "nope" in url: raise urllib.error.HTTPError(url,404,"",{},None)
    if url.endswith("/state"):
        return {"state":[{"type":"m.room.create","content":{"type":"eu.macet.psst.ptt"} if "ptt" in url else {}}]}
    if url.endswith("/members"): return {"members":["@a:psst.pro","@b:psst.pro"]}
    if url.endswith("/notify"): sent.append(body); return {"rejected":[]}
app._call=call
P="!ptt1:psst.pro"; G="!grp:psst.pro"
r=lambda a,t,b: app.ptt(a,t,json.dumps(b).encode())
assert r("register","Bearer A",{"room_id":P,"token":"ab"*16})==204
assert r("register","Bearer B",{"room_id":P,"token":"cd"*16})==204
assert r("register","Bearer C",{"room_id":P,"token":"ef"*16})==403   # not a member
assert r("register","Bearer A",{"room_id":G,"token":"ab"*16})==404   # not a PTT room
assert r("register","Bearer A",{"room_id":P,"token":"xyz"})==400
assert r("wake","Bearer X",{"room_id":P})==401
assert r("wake","Bearer A",{"room_id":P})==204
import base64
assert len(sent)==1 and [x["pushkey"] for x in sent[0]["notification"]["devices"]]==[base64.b64encode(bytes.fromhex("cd"*16)).decode()], sent
# Sygnal's APNs pushkin base64-decodes the pushkey: it must give back the iPhone's token (D150)
assert base64.b64decode(sent[0]["notification"]["devices"][0]["pushkey"]).hex()=="cd"*16
assert r("members","Bearer A",{"room_id":P})==(200,{"connected":["@a:psst.pro","@b:psst.pro"]})
assert r("members","Bearer C",{"room_id":P})==403
assert sent[0]["notification"]["devices"][0]["data"]["default_payload"]=={"psst_ptt":{"room_id":P,"sender":"@a:psst.pro"}}
assert r("unregister","Bearer B",{"room_id":P})==204
assert r("wake","Bearer A",{"room_id":P})==204 and len(sent)==1
assert oct(os.stat(os.environ["PTT_STORE"]).st_mode & 0o777)=="0o600"
assert r("wake","Bearer A",{"room_id":"!nope:psst.pro"})==404
print("all ok")
