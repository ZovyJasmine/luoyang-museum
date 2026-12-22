p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = "fmt='json', max_tokens=200"
new = "fmt=ANSWER_SCHEMA, max_tokens=200"
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("闲聊改用 ANSWER_SCHEMA 约束字段")