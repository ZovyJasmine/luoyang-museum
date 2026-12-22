p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

# 增加指代词判断函数
if "_is_pronoun_query" not in s.split("def agent_chat")[0]:
    block = ("PRONOUN_WORDS = ('它们', '这些', '那些', '它', '这件', '那件', '刚才')" + chr(10) + chr(10) +
             "def _is_pronoun_query(question):" + chr(10) +
             "    \"\"\"判断问题是否用了指代词（它们/这些/它…），是的话可以复用上一轮条件。\"\"\"" + chr(10) +
             "    return any(w in (question or '') for w in PRONOUN_WORDS)" + chr(10) + chr(10) + chr(10))
    marker = "def _trim_history("
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    print("_is_pronoun_query 已加入")

# 流式接口：同样支持
old = """    question = (request.args.get('question') or '').strip()
    try:
        history = json.loads(request.args.get('history') or '[]')
    except Exception:
        history = []"""
new = """    question = (request.args.get('question') or '').strip()
    try:
        history = json.loads(request.args.get('history') or '[]')
    except Exception:
        history = []
    last_conditions = request.args.get('lastConditions')
    if last_conditions:
        try:
            last_conditions = json.loads(last_conditions)
        except Exception:
            last_conditions = None"""
assert old in s
s = s.replace(old, new, 1)

old2 = """        # 1) 意图识别（非流式，很快）
        try:
            msgs = [{'role': 'system', 'content': INTENT_PROMPT}]
            msgs += _trim_history(history, rounds=1, max_len=100)
            msgs.append({'role': 'user', 'content': question})
            raw = _llm(msgs, fmt=INTENT_SCHEMA, max_tokens=120)
            cond = json.loads(raw)
        except Exception:
            cond = {'intent': 'chat', 'dynasty': '', 'category': '', 'keyword': question}"""
new2 = """        # 1) 意图识别：带指代词时复用上一轮条件
        if _is_pronoun_query(question) and last_conditions:
            cond = dict(last_conditions)
        else:
            try:
                msgs = [{'role': 'system', 'content': INTENT_PROMPT}]
                msgs += _trim_history(history, rounds=1, max_len=100)
                msgs.append({'role': 'user', 'content': question})
                raw = _llm(msgs, fmt=INTENT_SCHEMA, max_tokens=120)
                cond = json.loads(raw)
            except Exception:
                cond = {'intent': 'chat', 'dynasty': '', 'category': '', 'keyword': question}"""
assert old2 in s
s = s.replace(old2, new2, 1)

# meta 事件带 conditions，供 Java 落库
s = s.replace("yield _sse({'type': 'meta', 'intent': intent})",
              "yield _sse({'type': 'meta', 'intent': intent, 'conditions': cond})", 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("流式：指代复用 + meta 带条件 已加")