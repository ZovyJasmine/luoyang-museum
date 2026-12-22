p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

# 1) 检索条数从 6 提到 20（"都有哪些"这类问题要能列全）
s = s.replace("def _search_relics(cond, size=6):", "def _search_relics(cond, size=20):", 1)

# 2) 上下文里说明总数，并只列前 8 条，避免 prompt 过长
old = """def _format_context(relics, sites=None):
    lines = []
    for i, r in enumerate(relics, 1):"""
new = """def _format_context(relics, sites=None):
    lines = []
    shown = relics[:8]
    if len(relics) > len(shown):
        lines.append('共检索到 %d 件文物，以下列出前 %d 件：' % (len(relics), len(shown)))
    for i, r in enumerate(shown, 1):"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("检索条数与上下文说明已改")