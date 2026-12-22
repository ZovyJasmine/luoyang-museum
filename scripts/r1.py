p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
if "_trim_history" in s:
    print("已存在")
else:
    block = ("def _trim_history(history, rounds=2, max_len=120):" + chr(10) +
             "    \"\"\"取最近几轮对话作为上下文；助手长回答截断，避免 prompt 过长。\"\"\"" + chr(10) +
             "    if not history:" + chr(10) +
             "        return []" + chr(10) +
             "    out = []" + chr(10) +
             "    for m in history[-rounds * 2:]:" + chr(10) +
             "        role = m.get('role') or m.get('speaker') or 'user'" + chr(10) +
             "        content = (m.get('content') or '').strip()" + chr(10) +
             "        if role not in ('user', 'assistant'):" + chr(10) +
             "            role = 'user'" + chr(10) +
             "        if role == 'assistant' and len(content) > max_len:" + chr(10) +
             "            content = content[:max_len] + '…'" + chr(10) +
             "        if content:" + chr(10) +
             "            out.append({'role': role, 'content': content})" + chr(10) +
             "    return out" + chr(10) + chr(10) + chr(10))
    marker = "def _sse(obj):"
    assert marker in s
    s = s.replace(marker, block + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("_trim_history 已加入")