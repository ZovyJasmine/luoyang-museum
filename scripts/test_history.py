import json, urllib.parse, urllib.request
url = "http://localhost:8080/api/agent/history?sessionKey=" + urllib.parse.quote("multi-test-2")
r = json.loads(urllib.request.urlopen(url, timeout=20).read().decode())
print("code=%s 条数=%d" % (r["code"], len(r["data"])))
for m in r["data"]:
    print("  [%s] %s" % (m["role"], (m["content"] or "")[:55]))