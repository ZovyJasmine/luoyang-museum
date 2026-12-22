# -*- coding: utf-8 -*-
import os, time, urllib.request
BASE = "https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/"
OUT = r"D:\毕业设计\build\models\whisper-small"
os.makedirs(OUT, exist_ok=True)
for name in ["config.json", "tokenizer.json", "vocabulary.txt", "model.bin"]:
    dst = os.path.join(OUT, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        print("skip", name, os.path.getsize(dst)//1024//1024, "MB"); continue
    t0 = time.time()
    urllib.request.urlretrieve(BASE + name, dst)
    print("%-16s %6.1f MB %5.1fs" % (name, os.path.getsize(dst)/1024/1024, time.time()-t0), flush=True)