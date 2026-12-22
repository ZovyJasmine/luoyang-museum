import json, time, urllib.parse, urllib.request
q = urllib.parse.quote("唐代有哪些唐三彩？")
url = "http://localhost:8080/api/agent/chat/stream?question=" + q + "&sessionKey=stream-test"
t0 = time.time()
first = None
chunks = 0
text = ""
with urllib.request.urlopen(url, timeout=300) as r:
    print("HTTP", r.status, r.headers.get("Content-Type"))
    for raw in r:
        line = raw.decode("utf-8").strip()
        if not line.startswith("data: "): continue
        if first is None:
            first = time.time() - t0
        d = json.loads(line[6:])
        if d["type"] == "delta":
            chunks += 1
            text += d["text"]
        elif d["type"] == "meta":
            print("intent:", d["intent"])
        elif d["type"] == "relics":
            print("relics:", len(d["items"]))
print("首字节 %.1fs | 总耗时 %.1fs | 增量片段 %d" % (first or 0, time.time()-t0, chunks))
print("回答:", text)