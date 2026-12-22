p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = ("        raw_answer = _llm([{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}], fmt=ANSWER_SCHEMA," + chr(10) +
       "                          max_tokens=420).strip()")
new = ("        ctx_msgs = _trim_history(history, rounds=2, max_len=150)" + chr(10) +
       "        ctx_msgs.append({'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)})" + chr(10) +
       "        raw_answer = _llm(ctx_msgs, fmt=ANSWER_SCHEMA, max_tokens=420).strip()")
assert old in s, "未匹配"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("非流式问答分支已带上下文")