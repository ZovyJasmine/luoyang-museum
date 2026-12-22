p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

# system 里要有实质指令，不能只有 /no_think
s = s.replace("messages.insert(0, {'role': 'system', 'content': prefix})",
              "messages.insert(0, {'role': 'system', 'content': prefix + '你是洛阳博物馆的讲解员，严格按用户要求只输出 JSON，不要输出任何思考过程。'})", 1)

# 回答生成用字符串 json，兼容性最好
s = s.replace("fmt=ANSWER_SCHEMA, max_tokens=420", "fmt='json', max_tokens=420", 1)
s = s.replace("fmt=ANSWER_SCHEMA, max_tokens=200", "fmt='json', max_tokens=200", 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("已调整 system 指令与 format 参数")