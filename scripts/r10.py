p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

old = ("        if intent == 'chat' and not relics:" + chr(10) +
       "            msgs = [{'role': 'system', 'content': '/no_think 你是洛阳博物馆的讲解员，用一两句话友好地回答，只输出 JSON。'}," + chr(10) +
       "                    {'role': 'user', 'content': question}]" + chr(10) +
       "        else:" + chr(10) +
       "            context = _format_context(relics, sites)" + chr(10) +
       "            msgs = [{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}]")
new = ("        if intent == 'chat' and not relics:" + chr(10) +
       "            msgs = [{'role': 'system', 'content': '/no_think 你是洛阳博物馆的讲解员，用一两句话友好地回答，只输出 JSON。'}]" + chr(10) +
       "            msgs += _trim_history(history, rounds=2, max_len=150)" + chr(10) +
       "            msgs.append({'role': 'user', 'content': question})" + chr(10) +
       "        else:" + chr(10) +
       "            context = _format_context(relics, sites)" + chr(10) +
       "            msgs = _trim_history(history, rounds=2, max_len=150)" + chr(10) +
       "            msgs.append({'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)})")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("流式回答已带上下文")