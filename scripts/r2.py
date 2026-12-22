p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

# 1) 非流式：取 history + 意图识别带上下文
old = """    payload = request.get_json(silent=True) or {}
    question = (payload.get('question') or '').strip()
    if not question:
        return jsonify({'code': 400, 'msg': '问题不能为空', 'data': None}), 400

    # 1) 意图识别
    try:
        raw = _llm([{'role': 'system', 'content': INTENT_PROMPT},
                    {'role': 'user', 'content': question}],
                   fmt=INTENT_SCHEMA, max_tokens=120)"""
new = """    payload = request.get_json(silent=True) or {}
    question = (payload.get('question') or '').strip()
    history = payload.get('history') or []
    if not question:
        return jsonify({'code': 400, 'msg': '问题不能为空', 'data': None}), 400

    # 1) 意图识别（带最近两轮，解决「它」「这件」这类指代）
    try:
        msgs = [{'role': 'system', 'content': INTENT_PROMPT}]
        msgs += _trim_history(history, rounds=2, max_len=100)
        msgs.append({'role': 'user', 'content': question})
        raw = _llm(msgs, fmt=INTENT_SCHEMA, max_tokens=120)"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("非流式意图识别已带上下文")