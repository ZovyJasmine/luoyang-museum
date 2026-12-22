p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

# 2) 回答生成带上下文
old = """        raw_chat = _llm([{'role': 'system', 'content': '/no_think 你是洛阳博物馆的讲解员。用一两句话友好地回答，只输出 JSON 格式的 answer 字段。'},
                       {'role': 'user', 'content': question}], fmt=ANSWER_SCHEMA, max_tokens=200).strip()"""
new = """        chat_msgs = [{'role': 'system', 'content': '/no_think 你是洛阳博物馆的讲解员。用一两句话友好地回答，只输出 JSON 格式的 answer 字段。'}]
        chat_msgs += _trim_history(history, rounds=2, max_len=150)
        chat_msgs.append({'role': 'user', 'content': question})
        raw_chat = _llm(chat_msgs, fmt=ANSWER_SCHEMA, max_tokens=200).strip()"""
assert old in s
s = s.replace(old, new, 1)

old2 = """        context = _format_context(relics, sites)
        raw_answer = _llm([{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}],
                          fmt='json', max_tokens=420).strip()"""
new2 = """        context = _format_context(relics, sites)
        ctx_msgs = _trim_history(history, rounds=2, max_len=150)
        ctx_msgs.append({'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)})
        raw_answer = _llm(ctx_msgs, fmt='json', max_tokens=420).strip()"""
assert old2 in s
s = s.replace(old2, new2, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("非流式回答生成已带上下文")