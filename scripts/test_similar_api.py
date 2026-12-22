import json, urllib.request
r = json.loads(urllib.request.urlopen("http://localhost:8080/api/relics/59/similar", timeout=30).read().decode())
print("相似接口 code=%s 数量=%d" % (r["code"], len(r["data"])))
for x in r["data"][:4]:
    print("  ", x["name"], x["dynastyName"], x["categoryName"])