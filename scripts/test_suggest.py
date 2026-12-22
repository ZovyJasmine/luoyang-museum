import json, urllib.parse, urllib.request
for t in ["母骨童方雷是什么年代的", "掩饰出土了哪些文物", "介绍一下石碧鞋", "唐代有哪些唐三彩"]:
    url = "http://127.0.0.1:8081/suggest?text=" + urllib.parse.quote(t)
    d = json.loads(urllib.request.urlopen(url, timeout=20).read().decode())["data"]
    print("【%s】" % t)
    for x in d:
        print("    %s (%.2f) -> %s" % (x["name"], x["score"], x["corrected"]))