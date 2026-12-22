import json, urllib.request
u = "https://hf-mirror.com/api/models/Xenova/dinov2-base"
r = json.loads(urllib.request.urlopen(u, timeout=30).read().decode())
for s in r.get("siblings", []):
    print(s["rfilename"])