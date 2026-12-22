p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

old = ("    question = (request.args.get('question') or '').strip()" + chr(10) + chr(10) +
       "    def gen():")
new = ("    question = (request.args.get('question') or '').strip()" + chr(10) +
       "    try:" + chr(10) +
       "        history = json.loads(request.args.get('history') or '[]')" + chr(10) +
       "    except Exception:" + chr(10) +
       "        history = []" + chr(10) + chr(10) +
       "    def gen():")
assert old in s
s = s.replace(old, new, 1)

old2 = ("            raw = _llm([{'role': 'system', 'content': INTENT_PROMPT}," + chr(10) +
        "                        {'role': 'user', 'content': question}]," + chr(10) +
        "                       fmt=INTENT_SCHEMA, max_tokens=120)")
new2 = ("            msgs = [{'role': 'system', 'content': INTENT_PROMPT}]" + chr(10) +
        "            msgs += _trim_history(history, rounds=2, max_len=100)" + chr(10) +
        "            msgs.append({'role': 'user', 'content': question})" + chr(10) +
        "            raw = _llm(msgs, fmt=INTENT_SCHEMA, max_tokens=120)")
assert old2 in s
s = s.replace(old2, new2, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("流式接口：history 与意图识别已改")