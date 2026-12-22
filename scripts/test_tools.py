# -*- coding: utf-8 -*-
import json, time, urllib.request

TOOLS = [
    {"type": "function", "function": {
        "name": "search_relics",
        "description": "按朝代、文物分类或关键词检索洛阳博物馆的文物列表",
        "parameters": {"type": "object", "properties": {
            "dynasty": {"type": "string", "description": "朝代，如 唐、商、西周；不确定留空"},
            "category": {"type": "string", "description": "文物分类：青铜器/陶器/瓷器/玉器/佛教造像/石刻"},
            "keyword": {"type": "string", "description": "关键词，如 三彩、玉龙"}
        }}}},
    {"type": "function", "function": {
        "name": "get_relic_detail",
        "description": "查询某一件具体文物的详细资料",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string", "description": "文物名称"}
        }, "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "query_sites",
        "description": "按出土地名称查询该地出土了哪些文物",
        "parameters": {"type": "object", "properties": {
            "keyword": {"type": "string", "description": "出土地名称，如 偃师、孟津"}
        }, "required": ["keyword"]}}},
]

def call_tool_test(q):
    body = {
        "model": "qwen3:4b",
        "messages": [{"role": "system", "content": "/no_think"},
                     {"role": "user", "content": q}],
        "tools": TOOLS,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.1}
    }
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    r = json.loads(urllib.request.urlopen(req, timeout=120).read().decode())
    msg = r.get("message") or {}
    print("【%s】%.1fs" % (q, time.time() - t0))
    print("  content:", (msg.get("content") or "")[:60])
    for tc in (msg.get("tool_calls") or []):
        print("  tool_call:", tc["function"]["name"], tc["function"]["arguments"])

for q in ["唐代有哪些唐三彩？", "母鼓铜方罍是什么年代的？", "偃师出土了哪些文物？", "你好"]:
    try:
        call_tool_test(q)
    except Exception as e:
        print("【%s】ERR %s" % (q, str(e)[:80]))