p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
if "ANSWER_SCHEMA" not in s:
    schema = 'ANSWER_SCHEMA = {"type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"]}\n\n'
    s = s.replace("ANSWER_PROMPT = ", schema + "ANSWER_PROMPT = ", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("ANSWER_SCHEMA 已添加")
else:
    print("已存在")