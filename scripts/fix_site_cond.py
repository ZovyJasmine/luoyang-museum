p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
NL = chr(10)

# query_sites 返回可复用条件
old = "            return {'sites': [{'name': st['name'], 'count': len(st.get('items') or [])} for st in sites]," + NL + \
      "                    'relics': _context_items(relics)}, relics, None"
new = "            site_cond = {'intent': 'site', 'keyword': (args.get('keyword') or '').strip()," + NL + \
      "                         'dynasty': '', 'category': ''}" + NL + \
      "            return {'sites': [{'name': st['name'], 'count': len(st.get('items') or [])} for st in sites]," + NL + \
      "                    'relics': _context_items(relics)}, relics, site_cond"
assert old in s
s = s.replace(old, new, 1)

# 指代复用时按 intent 选工具（两处）
old2 = "        tool_calls = [{'function': {'name': 'search_relics', 'arguments': last_conditions}}]"
new2 = ("        reuse_tool = 'query_sites' if last_conditions.get('intent') == 'site' else 'search_relics'" + NL +
        "        tool_calls = [{'function': {'name': reuse_tool, 'arguments': last_conditions}}]")
n = s.count(old2)
s = s.replace(old2, new2)
print("指代复用按 intent 选工具，替换", n, "处")

# 旧的 stream 里也有一段（缩进 8 空格）
old3 = "            tool_calls = [{'function': {'name': 'search_relics', 'arguments': last_conditions}}]"
new3 = ("            reuse_tool = 'query_sites' if last_conditions.get('intent') == 'site' else 'search_relics'" + NL +
        "            tool_calls = [{'function': {'name': reuse_tool, 'arguments': last_conditions}}]")
n3 = s.count(old3)
s = s.replace(old3, new3)
print("另一处替换", n3)

open(p, "w", encoding="utf-8", newline="").write(s)