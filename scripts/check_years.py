import json, urllib.request
r = json.loads(urllib.request.urlopen("http://localhost:8080/api/relics?page=1&size=100", timeout=20).read().decode())
recs = r["data"]["records"]
years = sorted({x.get("unearthedYear") for x in recs if x.get("unearthedYear")})
print("记录数", len(recs), "| 有年份", sum(1 for x in recs if x.get("unearthedYear")), "| 无年份", sum(1 for x in recs if not x.get("unearthedYear")))
print("年份样例:", years[:8])