p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = "'enum': ['search', 'detail', 'site', 'chat']"
new = "'enum': ['search', 'detail', 'site', 'semantic', 'chat']"
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("enum 已加 semantic")