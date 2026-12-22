import json, time, urllib.parse, urllib.request
q = urllib.parse.quote("唐代有哪些唐三彩？")
url = "http://localhost:8080/api/agent/chat/stream?question=" + q + "&sessionKey=stream3"
t0 = time.time(); first = None; n = 0; text = ""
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
            print("intent:", d["intent"])
        elif d["type"] == "relics":
            print("relics:", len(d["items"]))
print("first %.1fs total %.1fs chunks %d" % (first or 0, time.time()-t0, n))
print("answer:", text)