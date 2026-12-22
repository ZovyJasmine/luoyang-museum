import json, urllib.request
def ask(q, key):
    body = json.dumps({"question": q, "sessionKey": key}).encode()
    req = urllib.request.Request("http://localhost:8080/api/agent/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=180).read().decode())["data"]

key = "multi-test-1"
d1 = ask("介绍一下母鼓铜方罍", key)
print("Q1:", "intent=%s" % d1["intent"], "| 条件:", d1["conditions"])
print("A1:", d1["answer"][:80])

d2 = ask("那它的出土地在哪", key)
print()
print("Q2:", "intent=%s" % d2["intent"], "| 条件:", d2["conditions"])
print("A2:", d2["answer"][:120])
print("命中:", [r["name"] for r in d2["relics"]])