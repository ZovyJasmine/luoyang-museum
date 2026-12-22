import json, time, urllib.parse, urllib.request
q = urllib.parse.quote("偃师出土了哪些文物？")
url = "http://localhost:8080/api/agent/chat/stream?question=" + q + "&sessionKey=fc-stream-1"
t0 = time.time(); first = None; n = 0; text = ""; meta = None
with urllib.request.urlopen(url, timeout=300) as r:
    for raw in r:
        line = raw.decode("utf-8").strip()
        if not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if not payload:
            continue
        if first is None:
            first = time.time() - t0
        d = json.loads(payload)
        if d["type"] == "delta":
            n += 1
            text += d["text"]
        elif d["type"] == "meta":
            meta = d
print("首事件 %.1fs | 总耗时 %.1fs | 片段 %d" % (first or 0, time.time()-t0, n))
print("meta:", meta)
print("回答:", text[:160])