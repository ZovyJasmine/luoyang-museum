p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

start = s.index("@app.post('/agent/chat')")
end = s.index("@app.get('/agent/chat/stream')")

new_func = '''@app.post('/agent/chat')
def agent_chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get('question') or '').strip()
    history = payload.get('history') or []
    last_conditions = _parse_conditions(payload.get('lastConditions'))
    if not question:
        return jsonify({'code': 400, 'msg': '问题不能为空', 'data': None}), 400

    msgs = [{'role': 'system', 'content': AGENT_PROMPT}]
    msgs += _trim_history(history, rounds=1, max_len=100)
    msgs.append({'role': 'user', 'content': question})

    # 指代词直接复用上一轮条件，不让模型猜
    if _is_pronoun_query(question) and last_conditions:
        tool_calls = [{'function': {'name': 'search_relics', 'arguments': last_conditions}}]
        assistant_msg = {'role': 'assistant', 'content': '', 'tool_calls': tool_calls}
        cond_used = last_conditions
        intent_hint = 'search'
    else:
        r1 = _chat_tools(msgs, TOOLS, max_tokens=200)
        assistant_msg = r1.get('message') or {}
        tool_calls = assistant_msg.get('tool_calls') or []
        cond_used = None
        intent_hint = 'chat'

    if not tool_calls:
        answer = (assistant_msg.get('content') or '').strip() or '你好，我是洛阳博物馆的讲解员助手。'
        return jsonify({'code': 200, 'msg': 'success',
                        'data': {'answer': answer, 'intent': 'chat',
                                 'conditions': None, 'relics': []}})

    msgs.append(assistant_msg)
    relics_all = []
    for tc in tool_calls:
        fn = tc.get('function') or {}
        name = fn.get('name')
        args = fn.get('arguments') or {}
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                args = {}
        result, relics, cond = _execute_tool(name, args)
        msgs.append({'role': 'tool', 'content': json.dumps(result, ensure_ascii=False)})
        relics_all += relics
        cond_used = cond_used or cond
        intent_hint = _intent_of(name)

    msgs.append({'role': 'user', 'content': ANSWER_HINT})
    r2 = _chat_tools(msgs, None, max_tokens=300)
    answer = ((r2.get('message') or {}).get('content') or '').strip()
    if not answer:
        answer = '抱歉，我暂时没有找到相关内容，你可以换个说法再问我。'

    return jsonify({'code': 200, 'msg': 'success',
                    'data': {'answer': answer, 'intent': intent_hint,
                             'conditions': cond_used, 'relics': _brief(_dedup(relics_all))}})


'''
s = s[:start] + new_func + s[end:]

# 辅助函数
if "_parse_conditions" not in s:
    helpers = ("def _parse_conditions(v):" + chr(10) +
               "    if not v:" + chr(10) +
               "        return None" + chr(10) +
               "    if isinstance(v, str):" + chr(10) +
               "        try:" + chr(10) +
               "            return json.loads(v)" + chr(10) +
               "        except Exception:" + chr(10) +
               "            return None" + chr(10) +
               "    return v if isinstance(v, dict) else None" + chr(10) + chr(10) +
               "def _intent_of(tool_name):" + chr(10) +
               "    return {'search_relics': 'search', 'get_relic_detail': 'detail'," + chr(10) +
               "            'query_sites': 'site', 'semantic_search': 'semantic'}.get(tool_name, 'search')" + chr(10) + chr(10) +
               "def _dedup(relics):" + chr(10) +
               "    seen, out = set(), []" + chr(10) +
               "    for r in relics:" + chr(10) +
               "        rid = r.get('id')" + chr(10) +
               "        if rid in seen:" + chr(10) +
               "            continue" + chr(10) +
               "        seen.add(rid)" + chr(10) +
               "        out.append(r)" + chr(10) +
               "    return out" + chr(10) + chr(10) + chr(10))
    marker = "PRONOUN_WORDS = "
    assert marker in s
    s = s.replace(marker, helpers + marker, 1)
    print("辅助函数已加入")

open(p, "w", encoding="utf-8", newline="").write(s)
print("非流式接口已改为 Function Calling")