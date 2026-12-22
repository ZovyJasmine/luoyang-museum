import os, urllib.request
OUT = r"D:\毕业设计\build\models\bge-small-zh"
BASE = "https://hf-mirror.com/Xenova/bge-small-zh-v1.5/raw/main/"
for name in ["tokenizer.json", "config.json", "tokenizer_config.json"]:
    dst = os.path.join(OUT, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        print("skip", name); continue
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=30).read()
    open(dst, "wb").write(data)
    print("OK", name, len(data), "bytes")