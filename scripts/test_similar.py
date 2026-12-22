import json, urllib.request
for rid in [2, 59, 34]:
    d = json.loads(urllib.request.urlopen("http://127.0.0.1:8081/similar/%d" % rid, timeout=30).read().decode())["data"]
    print("文物 %d 的相似:" % rid, [(x["name"], x["score"]) for x in d])