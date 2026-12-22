import json, urllib.request
body = json.dumps({"question": "有哪些一级文物？", "sessionKey": "rag5"}).encode()
req = urllib.request.Request("http://localhost:8080/api/agent/chat", data=body,
                             headers={"Content-Type": "application/json"})
r = json.loads(urllib.request.urlopen(req, timeout=180).read().decode())
d = r["data"]
print("intent:", d["intent"], "| 命中:", len(d["relics"]))
print("答:", d["answer"])