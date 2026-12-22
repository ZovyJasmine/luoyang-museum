p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
start = s.index("@app.get('/agent/chat/stream')")
end = s.index("if __name__ == '__main__':")

new_func = '''@app.get('/agent/chat/stream')
def agent_chat_stream():
    question = (request.args.get('question') or '').strip()
    try:
        history = json.loads(request.args.get('history') or '[]')
    except Exception:
        history = []
    last_conditions = _parse_conditions(request.args.get('lastConditions'))

    def gen():
        if not question:
            yield _sse({'type': 'error', 'message': '问题不能为空'})
            return

        msgs = [{'role': 'system', 'content': AGENT_PROMPT}]
        msgs += _trim_history(history, rounds=1, max_len=100)
        msgs.append({'role': 'user', 'content': question})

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
            yield _sse({'type': 'meta', 'intent': 'chat', 'conditions': None})
            yield _sse({'type': 'delta', 'text': answer})
            yield _sse({'type': 'done'})
            return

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

        unique = _dedup(relics_all)
        yield _sse({'type': 'meta', 'intent': intent_hint, 'conditions': cond_used})
        if unique:
            yield _sse({'type': 'relics', 'items': _brief(unique)})

        msgs.append({'role': 'user', 'content': ANSWER_HINT})
        try:
            with _chat_tools(msgs, None, max_tokens=300, stream=True) as r:
                for line in r:
                    if not line.strip():
                        continue
                    obj = json.loads(line)
                    piece = (obj.get('message') or {}).get('content', '')
                    if piece:
                        yield _sse({'type': 'delta', 'text': piece})
                    if obj.get('done'):
                        break
        except Exception as e:
            yield _sse({'type': 'error', 'message': str(e)[:80]})
            return

        yield _sse({'type': 'done'})

    return Response(gen(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


'''
s = s[:start] + new_func + s[end:]
open(p, "w", encoding="utf-8", newline="").write(s)
print("流式接口已改为 Function Calling")