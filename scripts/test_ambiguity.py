import json, urllib.request
def ask(q, key):
    body = json.dumps({"question": q, "sessionKey": key}).encode()
    req = urllib.request.Request("http://localhost:8080/api/agent/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=180).read().decode())["data"]

key = "ambiguity-test-1"
d1 = ask("唐三彩都有什么", key)
print("Q1:", d1["intent"], d1["conditions"], "命中", len(d1["relics"]))
d2 = ask("陶器都有哪些", key)
print("Q2:", d2["intent"], d2["conditions"], "命中", len(d2["relics"]))
d3 = ask("它们都出土在哪儿", key)
print("Q3:", d3["intent"], d3["conditions"], "命中", len(d3["relics"]))
print("A3:", d3["answer"][:160])