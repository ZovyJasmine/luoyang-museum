p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = '只输出 JSON：{"answer":"你的回答"}'
new = '只输出 JSON：{{"answer":"你的回答"}}'
assert old in s, "未找到"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("花括号已转义")