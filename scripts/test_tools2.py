# -*- coding: utf-8 -*-
import json, time, urllib.request
TOOLS = [
    {"type": "function", "function": {
        "name": "search_relics",
        "description": "按朝代、分类或关键词检索文物列表",
        "parameters": {"type": "object", "properties": {
            "dynasty": {"type": "string"},
            "category": {"type": "string"},
            "keyword": {"type": "string"}
        }}}},
    {"type": "function", "function": {
        "name": "get_relic_detail",
        "description": "查询某一件具体文物",
        "parameters": {"type": "object", "properties": {"name": {"type": "string"}},
                       "required": ["name"]}}},
]
def run(q, sys_prompt, num_predict):
    body = {
        "model": "qwen3:4b",
        "messages": [{"role": "system", "content": sys_prompt}, {"role": "user", "content": q}],
        "tools": TOOLS, "stream": False, "think": False,
        "options": {"temperature": 0.1, "num_predict": num_predict}
    }
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    r = json.loads(urllib.request.urlopen(req, timeout=180).read().decode())
    msg = r.get("message") or {}
    dt = time.time() - t0
    tcs = msg.get("tool_calls") or []
    print("  %.1fs | content=%r | tool=%s" % (dt, (msg.get("content") or "")[:30],
          [(t["function"]["name"], t["function"]["arguments"]) for t in tcs]))

q = "唐代有哪些唐三彩？"
print("A) 极简 system:")
run(q, "/no_think", 300)
print("B) 完整 system + 短输出:")
run(q, "/no_think 你是洛阳博物馆文物助手。需要查询数据时直接调用工具，禁止输出任何思考过程或解释。", 120)