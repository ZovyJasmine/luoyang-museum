import os, time, urllib.request
BASE = "https://hf-mirror.com/Xenova/bge-small-zh-v1.5/resolve/main/"
OUT = r"D:\毕业设计\build\models\bge-small-zh"
os.makedirs(OUT, exist_ok=True)
for name, path in [("onnx/model.onnx","model.onnx"), ("tokenizer.json","tokenizer.json"),
                   ("config.json","config.json"), ("tokenizer_config.json","tokenizer_config.json")]:
    dst = os.path.join(OUT, path)
    if os.path.exists(dst) and os.path.getsize(dst) > 500:
        print("skip", path, os.path.getsize(dst)//1024, "KB"); continue
    t0 = time.time()
    urllib.request.urlretrieve(BASE + name, dst)
    print("%-22s %6.1f MB %4.1fs" % (path, os.path.getsize(dst)/1024/1024, time.time()-t0), flush=True)