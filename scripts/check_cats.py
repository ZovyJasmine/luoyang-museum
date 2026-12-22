import json, urllib.request
for t in ("dynasty", "category"):
    d = json.loads(urllib.request.urlopen("http://localhost:8080/api/categories?type=" + t, timeout=20).read().decode())["data"]
    print("%s 共 %d 项，末两位: %s" % (t, len(d), [x["name"] for x in d[-2:]]))