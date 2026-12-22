import json, urllib.request
for rid in [1, 2, 3, 4, 5, 6, 7, 8]:
    urllib.request.urlopen("http://localhost:8080/api/relics/%d" % rid, timeout=20).read()
print("已访问 8 个详情页")