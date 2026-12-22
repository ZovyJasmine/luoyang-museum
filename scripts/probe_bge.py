import json, urllib.request
u = "https://hf-mirror.com/api/models/Xenova/bge-small-zh-v1.5"
r = json.loads(urllib.request.urlopen(u, timeout=30).read().decode())
for s in r.get("siblings", []):
    print(s["rfilename"])