import json, urllib.request
def ask(q, key):
    body = json.dumps({"question": q, "sessionKey": key}).encode()
    req = urllib.request.Request("http://localhost:8080/api/agent/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=180).read().decode())["data"]

key = "multi-test-2"
d1 = ask("唐代有哪些唐三彩？", key)
print("Q1:", d1["intent"], d1["conditions"])
print("A1:", d1["answer"][:70])
d2 = ask("它们都是在哪出土的？", key)
print("Q2:", d2["intent"], d2["conditions"])
print("A2:", d2["answer"][:170])
print("命中数:", len(d2["relics"]))