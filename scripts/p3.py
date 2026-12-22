p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
NL = chr(10)

# 先改流式接口（12 空格缩进）
old2 = ("            if intent == 'search':" + NL +
        "                relics = _search_relics(cond)" + NL +
        "            elif intent == 'detail':")
new2 = ("            if intent == 'search':" + NL +
        "                relics = _search_relics(cond)" + NL +
        "                if len(relics) < 3:" + NL +
        "                    seen = {r.get('id') for r in relics}" + NL +
        "                    relics += [r for r in _semantic_relics(question) if r.get('id') not in seen]" + NL +
        "            elif intent == 'semantic':" + NL +
        "                relics = _semantic_relics(question)" + NL +
        "            elif intent == 'detail':")
assert s.count(old2) == 1, ("old2", s.count(old2))
s = s.replace(old2, new2, 1)

# 再改非流式接口（8 空格缩进）
old1 = ("        if intent == 'search':" + NL +
        "            relics = _search_relics(cond)" + NL +
        "        elif intent == 'detail':")
new1 = ("        if intent == 'search':" + NL +
        "            relics = _search_relics(cond)" + NL +
        "            if len(relics) < 3:" + NL +
        "                seen = {r.get('id') for r in relics}" + NL +
        "                relics += [r for r in _semantic_relics(question) if r.get('id') not in seen]" + NL +
        "        elif intent == 'semantic':" + NL +
        "            relics = _semantic_relics(question)" + NL +
        "        elif intent == 'detail':")
assert s.count(old1) == 1, ("old1", s.count(old1))
s = s.replace(old1, new1, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("两个接口已接入混合检索")