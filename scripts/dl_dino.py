# -*- coding: utf-8 -*-
import os, time, urllib.request
BASE = "https://hf-mirror.com/Xenova/dinov2-base/resolve/main/"
OUT = r"D:\毕业设计\build\models\dinov2-base"
os.makedirs(OUT, exist_ok=True)
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
for name in ["config.json", "preprocessor_config.json", "onnx/model.onnx"]:
    dst = os.path.join(OUT, name.replace("/", "_"))
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        print("skip", name, os.path.getsize(dst)//1024//1024, "MB"); continue
    t0 = time.time()
    req = urllib.request.Request(BASE + name, headers=HDR)
    with urllib.request.urlopen(req, timeout=180) as r, open(dst, "wb") as f:
        while True:
            chunk = r.read(1024 * 512)
            if not chunk: break
            f.write(chunk)
    print("%-28s %6.1f MB %5.1fs" % (name, os.path.getsize(dst)/1024/1024, time.time()-t0), flush=True)

import json
cfg = json.load(open(os.path.join(OUT, "preprocessor_config.json"), encoding="utf-8"))
print("size:", cfg.get("size"), "| crop:", cfg.get("crop_size"))
print("mean:", cfg.get("image_mean"), "| std:", cfg.get("image_std"))
import onnxruntime as ort
s = ort.InferenceSession(os.path.join(OUT, "onnx_model.onnx"), providers=["CPUExecutionProvider"])
print("输入:", [(i.name, i.shape) for i in s.get_inputs()])
print("输出:", [(o.name, o.shape) for o in s.get_outputs()])