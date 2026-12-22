p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = "    kw = (cond.get('keyword') or '').strip()" + chr(10) + "    if kw:" + chr(10) + "        params['keyword'] = kw"
new = ("    kw = (cond.get('keyword') or '').strip()" + chr(10) +
       "    # 按文物等级查询：列表接口不支持 level 条件，取全量后本地过滤" + chr(10) +
       "    for word, lv in (('一级', 1), ('二级', 2), ('三级', 3)):" + chr(10) +
       "        if word in kw:" + chr(10) +
       "            data = _http_json(BACKEND + '/api/relics?page=1&size=100')" + chr(10) +
       "            recs = (data.get('data') or {}).get('records') or []" + chr(10) +
       "            return [r for r in recs if r.get('level') == lv]" + chr(10) +
       "    if kw:" + chr(10) +
       "        params['keyword'] = kw")
assert old in s, "未匹配"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已支持按文物等级查询")