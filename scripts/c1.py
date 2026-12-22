p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

# 1) 非流式：指代复用上一轮条件
old = """    payload = request.get_json(silent=True) or {}
    question = (payload.get('question') or '').strip()
    history = payload.get('history') or []"""
new = """    payload = request.get_json(silent=True) or {}
    question = (payload.get('question') or '').strip()
    history = payload.get('history') or []
    last_conditions = payload.get('lastConditions')
    if isinstance(last_conditions, str):
        try:
            last_conditions = json.loads(last_conditions)
        except Exception:
            last_conditions = None"""
assert old in s
s = s.replace(old, new, 1)

old2 = """    # 1) 意图识别（带最近两轮，解决「它」「这件」这类指代）
    try:"""
new2 = """    # 1) 意图识别：问题里带指代词时，直接复用上一轮的检索条件
    if _is_pronoun_query(question) and last_conditions:
        cond = dict(last_conditions)
    else:
        cond = None

    if cond is None:
        try:"""
assert old2 in s
s = s.replace(old2, new2, 1)

# 调整缩进：原 try 块体需要多缩进一级
old3 = """        msgs = [{'role': 'system', 'content': INTENT_PROMPT}]
        msgs += _trim_history(history, rounds=1, max_len=100)
        msgs.append({'role': 'user', 'content': question})
        raw = _llm(msgs, fmt=INTENT_SCHEMA, max_tokens=120)
        cond = json.loads(raw)
    except Exception:
        cond = {'intent': 'chat', 'dynasty': '', 'category': '', 'keyword': question}"""
new3 = """            msgs = [{'role': 'system', 'content': INTENT_PROMPT}]
            msgs += _trim_history(history, rounds=1, max_len=100)
            msgs.append({'role': 'user', 'content': question})
            raw = _llm(msgs, fmt=INTENT_SCHEMA, max_tokens=120)
            cond = json.loads(raw)
        except Exception:
            cond = {'intent': 'chat', 'dynasty': '', 'category': '', 'keyword': question}"""
assert old3 in s
s = s.replace(old3, new3, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("非流式：指代复用已加")