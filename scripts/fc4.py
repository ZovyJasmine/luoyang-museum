p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

if "def _parse_conditions" not in s:
    helpers = ("def _parse_conditions(v):" + chr(10) +
               "    if not v:" + chr(10) +
               "        return None" + chr(10) +
               "    if isinstance(v, str):" + chr(10) +
               "        try:" + chr(10) +
               "            return json.loads(v)" + chr(10) +
               "        except Exception:" + chr(10) +
               "            return None" + chr(10) +
               "    return v if isinstance(v, dict) else None" + chr(10) + chr(10) +
               "def _intent_of(tool_name):" + chr(10) +
               "    return {'search_relics': 'search', 'get_relic_detail': 'detail'," + chr(10) +
               "            'query_sites': 'site', 'semantic_search': 'semantic'}.get(tool_name, 'search')" + chr(10) + chr(10) +
               "def _dedup(relics):" + chr(10) +
               "    seen, out = set(), []" + chr(10) +
               "    for r in relics:" + chr(10) +
               "        rid = r.get('id')" + chr(10) +
               "        if rid in seen:" + chr(10) +
               "            continue" + chr(10) +
               "        seen.add(rid)" + chr(10) +
               "        out.append(r)" + chr(10) +
               "    return out" + chr(10) + chr(10) + chr(10))
    marker = "PRONOUN_WORDS = "
    assert marker in s
    s = s.replace(marker, helpers + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("辅助函数已加入")
else:
    print("已存在")