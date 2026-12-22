p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = "        sites = _http_json(BACKEND + '/api/sites')" + chr(10) + \
      "        words += [x['name'] for x in (sites.get('data') or [])]"
new = ("        sites = _http_json(BACKEND + '/api/sites')" + chr(10) +
       "        words += [x['name'] for x in (sites.get('data') or [])]" + chr(10) +
       "        # 县级地名单独加，完整地址里匹配不到" + chr(10) +
       "        words += ['偃师', '孟津', '伊川', '洛宁', '新安', '宜阳', '嵩县', '栾川', '汝阳', '洛阳']")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("县级地名已加入词表")