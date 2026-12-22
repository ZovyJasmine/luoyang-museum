p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = "用一两句话友好地回答。'"
new = "用一两句话友好地回答，只输出 JSON 格式的 answer 字段。'"
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已修改闲聊提示词")