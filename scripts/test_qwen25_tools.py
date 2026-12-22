# -*- coding: utf-8 -*-
import json, time, urllib.request
TOOLS = [
    {"type": "function", "function": {
        "name": "search_relics",
        "description": "按朝代、分类或关键词检索洛阳博物馆文物列表",
        "parameters": {"type": "object", "properties": {
            "dynasty": {"type": "string", "description": "朝代，如 唐、商、西周，不确定留空"},
            "category": {"type": "string", "description": "青铜器/陶器/瓷器/玉器/佛教造像/石刻"},
            "keyword": {"type": "string", "description": "关键词，如 三彩、玉龙"}
        }}}},
    {"type": "function", "function": {
        "name": "get_relic_detail",
        "description": "查询某一件具体文物的资料",
        "parameters": {"type": "object", "properties": {"name": {"type": "string"}},
                       "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "query_sites",
        "description": "按出土地查询该地出土的文物",
        "parameters": {"type": "object", "properties": {"keyword": {"type": "string"}},
                       "required": ["keyword"]}}},
]
def run(q):
    body = {"model": "qwen2.5:3b",
            "messages": [{"role": "system", "content": "你是洛阳博物馆文物助手，需要数据时调用工具。"},
                         {"role": "user", "content": q}],
            "tools": TOOLS, "stream": False, "think": False,
            "options": {"temperature": 0.1, "num_predict": 200}}
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    r = json.loads(urllib.request.urlopen(req, timeout=120).read().decode())
    msg = r.get("message") or {}
    tcs = msg.get("tool_calls") or []
    print("【%s】%.1fs content=%r" % (q, time.time()-t0, (msg.get("content") or "")[:30]))
    for t in tcs:
        print("    tool=%s args=%s" % (t["function"]["name"], t["function"]["arguments"]))

for q in ["唐代有哪些唐三彩？", "母鼓铜方罍是什么年代的？", "偃师出土了哪些文物？", "你好"]:
    try: run(q)
    except Exception as e: print("【%s】ERR %s" % (q, str(e)[:70]))