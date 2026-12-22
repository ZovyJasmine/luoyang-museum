p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

old = ("        raw_chat = _llm([{'role': 'system', 'content': '你是洛阳博物馆的讲解员。用一两句话友好地回答，只输出 JSON 格式的 answer 字段。'}," + chr(10) +
       "                       {'role': 'user', 'content': question}], fmt=ANSWER_SCHEMA, max_tokens=200).strip()")
new = ("        chat_msgs = [{'role': 'system', 'content': '你是洛阳博物馆的讲解员。用一两句话友好地回答，只输出 JSON 格式的 answer 字段。'}]" + chr(10) +
       "        chat_msgs += _trim_history(history, rounds=2, max_len=150)" + chr(10) +
       "        chat_msgs.append({'role': 'user', 'content': question})" + chr(10) +
       "        raw_chat = _llm(chat_msgs, fmt=ANSWER_SCHEMA, max_tokens=200).strip()")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("闲聊分支已带上下文")