import json, urllib.request
def ask(q, key):
    body = json.dumps({"question": q, "sessionKey": key}).encode()
    req = urllib.request.Request("http://localhost:8080/api/agent/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=180).read().decode())["data"]

key = "single-test-9"
d1 = ask("介绍一下母鼓铜方罍", key)
print("Q1:", d1["intent"], d1["conditions"])
d2 = ask("那它的出土地在哪", key)
print("Q2:", d2["intent"], d2["conditions"])
print("A2:", d2["answer"][:80])