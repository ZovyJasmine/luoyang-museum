import json, time, urllib.parse, urllib.request
q = urllib.parse.quote("偃师出土了哪些文物？")
url = "http://localhost:8080/api/agent/chat/stream?question=" + q + "&sessionKey=t-" + str(int(time.time()))
t0 = time.time()
marks = []
with urllib.request.urlopen(url, timeout=300) as r:
    for raw in r:
        t = time.time() - t0
        line = raw.decode("utf-8").strip()
        if not line.startswith("data:"):
            continue
        marks.append((t, line[5:].strip()[:40]))
print("共收到 %d 条事件" % len(marks))
print("前 5 条:")
for t, s in marks[:5]:
    print("  %.2fs  %s" % (t, s))
print("后 3 条:")
for t, s in marks[-3:]:
    print("  %.2fs  %s" % (t, s))
if len(marks) > 1:
    print("时间跨度 %.2fs" % (marks[-1][0] - marks[0][0]))