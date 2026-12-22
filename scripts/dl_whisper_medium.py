# -*- coding: utf-8 -*-
import os, time, urllib.request
BASE = "https://hf-mirror.com/Systran/faster-whisper-medium/resolve/main/"
OUT = r"D:\毕业设计\build\models\whisper-medium"
os.makedirs(OUT, exist_ok=True)
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
for name in ["config.json", "tokenizer.json", "vocabulary.txt", "model.bin"]:
    dst = os.path.join(OUT, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        print("skip", name, os.path.getsize(dst)//1024//1024, "MB"); continue
    t0 = time.time()
    req = urllib.request.Request(BASE + name, headers=HDR)
    with urllib.request.urlopen(req, timeout=180) as r, open(dst, "wb") as f:
        while True:
            chunk = r.read(1024 * 512)
            if not chunk:
                break
            f.write(chunk)
    print("%-16s %6.1f MB %5.1fs" % (name, os.path.getsize(dst)/1024/1024, time.time()-t0), flush=True)