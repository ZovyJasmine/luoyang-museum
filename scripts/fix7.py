import re
p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
new = 'ANSWER_PROMPT = """/no_think' + chr(10) + \
      '用 2 到 3 句话回答，口语化，只用下面资料里的信息，不要编造。' + chr(10) + \
      '只输出 JSON：{"answer":"你的回答"}' + chr(10) + chr(10) + \
      '问题：{question}' + chr(10) + chr(10) + \
      '资料：' + chr(10) + '{context}' + chr(10) + '"""'
s2, n = re.subn(r'ANSWER_PROMPT = """.*?"""', new, s, count=1, flags=re.S)
assert n == 1, n
open(p, "w", encoding="utf-8", newline="").write(s2)
print("ANSWER_PROMPT 已精简")