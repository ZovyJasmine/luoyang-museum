import json, time, urllib.request
body = {
    "model": "qwen3:4b",
    "messages": [
        {"role": "system", "content": "/no_think 你是洛阳博物馆讲解员，只用资料回答，2到3句话，口语化。"},
        {"role": "user", "content": "资料：母鼓铜方罍（商·青铜器），出土于洛阳北窑庞家沟。\n问题：它是什么年代的？"}
    ],
    "stream": True,
    "think": False,
    "options": {"temperature": 0.2, "num_predict": 200}
}
req = urllib.request.Request("http://127.0.0.1:11434/api/chat",
    data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
t0 = time.time()
out = []
with urllib.request.urlopen(req, timeout=120) as r:
    for line in r:
        if not line.strip(): continue
        obj = json.loads(line)
        piece = (obj.get("message") or {}).get("content", "")
        if piece:
            out.append(piece)
            print(piece, end="", flush=True)
        if obj.get("done"): break
print()
print("--- 用时 %.1fs，共 %d 个片段 ---" % (time.time()-t0, len(out)))