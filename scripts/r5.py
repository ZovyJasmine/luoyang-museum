p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

old = ("        context = _format_context(relics, sites)" + chr(10) +
       "        raw_answer = _llm([{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}]," + chr(10) +
       "                          fmt='json', max_tokens=420).strip()")
new = ("        context = _format_context(relics, sites)" + chr(10) +
       "        ctx_msgs = _trim_history(history, rounds=2, max_len=150)" + chr(10) +
       "        ctx_msgs.append({'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)})" + chr(10) +
       "        raw_answer = _llm(ctx_msgs, fmt='json', max_tokens=420).strip()")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("知识问答分支已带上下文")