import json, time, urllib.request
def ask(q, key):
    body = json.dumps({"question": q, "sessionKey": key}).encode()
    req = urllib.request.Request("http://localhost:8080/api/agent/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    d = json.loads(urllib.request.urlopen(req, timeout=180).read().decode())["data"]
    return d, time.time() - t0

for q in ["唐代有哪些唐三彩？", "母鼓铜方罍是什么年代的？", "偃师出土了哪些文物？",
          "和丝绸之路有关的文物", "你好"]:
    d, dt = ask(q, "fc-final")
    print("【%s】%.1fs intent=%s cond=%s relics=%d" % (q, dt, d.get("intent"), d.get("conditions"), len(d.get("relics") or [])))
    print("   ", (d.get("answer") or "")[:95])