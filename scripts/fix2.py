p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

old1 = "answer = _llm([{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}],"
new1 = "raw_answer = _llm([{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}], fmt=ANSWER_SCHEMA,"
if old1 in s:
    s = s.replace(old1, new1, 1)
    s = s.replace("max_tokens=320).strip()", "max_tokens=420).strip()\n        try:\n            answer = (json.loads(raw_answer) or {}).get('answer', '').strip()\n        except Exception:\n            answer = raw_answer", 1)
    print("回答调用已改")

old2 = "answer = _llm([{'role': 'system', 'content': '你是洛阳博物馆的讲解员。用一两句话友好地回答。'},"
new2 = "raw_chat = _llm([{'role': 'system', 'content': '你是洛阳博物馆的讲解员。用一两句话友好地回答。'},"
if old2 in s:
    s = s.replace(old2, new2, 1)
    s = s.replace("max_tokens=160).strip()", "fmt=ANSWER_SCHEMA, max_tokens=200).strip()\n        try:\n            answer = (json.loads(raw_chat) or {}).get('answer', '').strip()\n        except Exception:\n            answer = raw_chat", 1)
    print("闲聊调用已改")

open(p, "w", encoding="utf-8", newline="").write(s)