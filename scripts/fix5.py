p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = "def _llm(messages, fmt=None, max_tokens=400):" + chr(10) + "    body = {"
new = ("def _llm(messages, fmt=None, max_tokens=400):" + chr(10) +
       "    # Qwen3 必须把 /no_think 放在 system 开头，配合 think=False 才能真正关闭思考" + chr(10) +
       "    messages = [dict(m) for m in messages]" + chr(10) +
       "    prefix = '/no_think' + chr(10)" + chr(10) +
       "    if messages and messages[0].get('role') == 'system':" + chr(10) +
       "        if not str(messages[0].get('content', '')).startswith('/no_think'):" + chr(10) +
       "            messages[0]['content'] = prefix + str(messages[0].get('content', ''))" + chr(10) +
       "    else:" + chr(10) +
       "        messages.insert(0, {'role': 'system', 'content': prefix})" + chr(10) +
       "    body = {")
assert old in s, "未找到 _llm 函数"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("_llm 已自动注入 /no_think")