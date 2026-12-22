import json, urllib.request
def ask(q, key):
    body = json.dumps({"question": q, "sessionKey": key}).encode()
    req = urllib.request.Request("http://localhost:8080/api/agent/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=180).read().decode())["data"]

key = "fc-multi-1"
for q in ["唐三彩都有什么", "陶器都有哪些", "它们都出土在哪儿"]:
    d = ask(q, key)
    print("【%s】intent=%s cond=%s relics=%d" % (q, d.get("intent"), d.get("conditions"), len(d.get("relics") or [])))
    print("   ", (d.get("answer") or "")[:100])