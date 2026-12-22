# -*- coding: utf-8 -*-
import json, time, urllib.request

def chat(messages, tools=None, num_predict=300):
    body = {"model": "qwen2.5:3b", "messages": messages, "stream": False,
            "options": {"temperature": 0.2, "num_predict": num_predict}}
    if tools: body["tools"] = tools
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=120).read().decode())

TOOLS = [{"type": "function", "function": {
    "name": "search_relics", "description": "按朝代、分类或关键词检索文物列表",
    "parameters": {"type": "object", "properties": {
        "dynasty": {"type": "string"}, "category": {"type": "string"}, "keyword": {"type": "string"}}}}}]

msgs = [{"role": "system", "content": "你是洛阳博物馆文物助手，需要数据时调用工具。"},
        {"role": "user", "content": "唐代有哪些唐三彩？"}]
t0 = time.time()
r1 = chat(msgs, TOOLS)
m1 = r1["message"]
print("第1轮 %.1fs tool_calls=%d" % (time.time()-t0, len(m1.get("tool_calls") or [])))

msgs.append(m1)
fake = [{"name": "三彩蓝釉白斑马", "dynasty": "唐", "category": "陶器", "provenance": "洛阳关林配件厂唐墓"},
        {"name": "三彩骑马女俑", "dynasty": "唐", "category": "陶器", "provenance": "安菩夫妇墓"}]
msgs.append({"role": "tool", "content": json.dumps(fake, ensure_ascii=False)})
msgs.append({"role": "user", "content": "请根据上面的检索结果，用两三句话向游客介绍，不要编造。"})

t1 = time.time()
r2 = chat(msgs, None, 200)
print("第2轮 %.1fs" % (time.time()-t1))
print("回答:", (r2["message"].get("content") or "").strip()[:200])