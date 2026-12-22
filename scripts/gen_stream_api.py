p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()

if "/agent/chat/stream" in s:
    print("已存在流式接口")
else:
    block = chr(10) * 2 + '''# ---------- 流式输出 ----------

def _llm_stream(messages, fmt=None, max_tokens=400):
    """流式调用 Ollama，逐个片段产出 content。"""
    msgs = [dict(m) for m in messages]
    prefix = '/no_think' + chr(10)
    if msgs and msgs[0].get('role') == 'system':
        if not str(msgs[0].get('content', '')).startswith('/no_think'):
            msgs[0]['content'] = prefix + str(msgs[0].get('content', ''))
    else:
        msgs.insert(0, {'role': 'system', 'content': prefix + '只输出要求的 JSON，不要输出思考过程。'})

    body = {
        'model': MODEL,
        'messages': msgs,
        'stream': True,
        'think': False,
        'options': {'temperature': 0.2, 'num_predict': max_tokens},
    }
    if fmt:
        body['format'] = fmt
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=180) as r:
        for line in r:
            if not line.strip():
                continue
            obj = json.loads(line)
            piece = (obj.get('message') or {}).get('content', '')
            if piece:
                yield piece
            if obj.get('done'):
                break


def _json_answer_stream(pieces):
    """从流式的 {"answer":"..."} 中边解析边产出正文，跳过 JSON 外壳。"""
    buf = ''
    started = False
    while True:
        try:
            piece = next(pieces)
        except StopIteration:
            break
        buf += piece

        if not started:
            marker = '"answer"'
            i = buf.find(marker)
            if i < 0:
                continue
            j = buf.find(':', i + len(marker))
            if j < 0:
                continue
            k = buf.find('"', j + 1)
            if k < 0:
                continue
            buf = buf[k + 1:]
            started = True

        # 扫描到未转义的结尾引号，之前的都是正文
        out, idx, safe = [], 0, len(buf)
        while idx < len(buf):
            c = buf[idx]
            if c == '\\\\':
                if idx + 1 >= len(buf):
                    safe = idx
                    break
                nxt = buf[idx + 1]
                if nxt == 'u':
                    if idx + 6 > len(buf):
                        safe = idx
                        break
                    out.append(chr(int(buf[idx + 2:idx + 6], 16)))
                    idx += 6
                    continue
                out.append({'n': chr(10), 't': chr(9), 'r': ''}.get(nxt, nxt))
                idx += 2
                continue
            if c == '"':
                safe = idx
                if out:
                    yield ''.join(out)
                return
            out.append(c)
            idx += 1

        if out:
            yield ''.join(out)
        buf = buf[safe:]


def _sse(obj):
    return 'data: ' + json.dumps(obj, ensure_ascii=False) + chr(10) + chr(10)


@app.get('/agent/chat/stream')
def agent_chat_stream():
    question = (request.args.get('question') or '').strip()

    def gen():
        if not question:
            yield _sse({'type': 'error', 'message': '问题不能为空'})
            return

        # 1) 意图识别（非流式，很快）
        try:
            raw = _llm([{'role': 'system', 'content': INTENT_PROMPT},
                        {'role': 'user', 'content': question}],
                       fmt=INTENT_SCHEMA, max_tokens=120)
            cond = json.loads(raw)
        except Exception:
            cond = {'intent': 'chat', 'dynasty': '', 'category': '', 'keyword': question}
        intent = cond.get('intent', 'chat')
        yield _sse({'type': 'meta', 'intent': intent})

        # 2) 查数据
        relics, sites = [], []
        try:
            if intent == 'search':
                relics = _search_relics(cond)
            elif intent == 'detail':
                if not cond.get('keyword'):
                    cond['keyword'] = question
                relics = _search_relics(cond, size=2)
            elif intent == 'site':
                sites = _search_sites(cond.get('keyword') or question)
                for x in sites:
                    relics.extend(x.get('items') or [])
                relics = relics[:8]
        except Exception:
            pass
        if relics:
            yield _sse({'type': 'relics', 'items': _brief(relics)})

        # 3) 流式生成回答
        if intent == 'chat' and not relics:
            msgs = [{'role': 'system', 'content': '/no_think 你是洛阳博物馆的讲解员，用一两句话友好地回答，只输出 JSON。'},
                    {'role': 'user', 'content': question}]
        else:
            context = _format_context(relics, sites)
            msgs = [{'role': 'user', 'content': ANSWER_PROMPT.format(question=question, context=context)}]

        try:
            for chunk in _json_answer_stream(_llm_stream(msgs, fmt=ANSWER_SCHEMA, max_tokens=420)):
                yield _sse({'type': 'delta', 'text': chunk})
        except Exception as e:
            yield _sse({'type': 'error', 'message': str(e)[:80]})
            return

        yield _sse({'type': 'done'})

    return Response(gen(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})
'''
    marker = "if __name__ == '__main__':"
    s = s.replace(marker, block.strip(chr(10)) + chr(10) + chr(10) + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("流式接口已加入 app.py")