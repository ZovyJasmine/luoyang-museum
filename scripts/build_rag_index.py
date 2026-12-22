# -*- coding: utf-8 -*-
import json, os, subprocess, time
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

D = r"D:\毕业设计\build\models\bge-small-zh"
OUT = os.path.join(D, "relic_index.npy")
META = os.path.join(D, "relic_index.json")

mysql = r"C:\Program Files\MySQL\MySQL Server 8.1\bin\mysql.exe"
def run(q):
    return subprocess.run([mysql, "-uroot", "-p123456", "-D", "luoyang_museum", "-N", "-B",
                           "--default-character-set=utf8mb4", "-e", q],
                          capture_output=True, encoding="utf-8").stdout

names = {}
for line in run("SELECT id,name FROM relic_category;").strip().splitlines():
    p = line.split("\t")
    if len(p) >= 2:
        names[int(p[0])] = p[1]

rows = []
for line in run("SELECT id,name,dynasty_id,category_id,provenance,summary,description FROM relic ORDER BY id;").strip().splitlines():
    p = line.split("\t")
    if len(p) < 7:
        continue
    rid, name, did, cid, prov, summary, desc = p[0], p[1], p[2], p[3], p[4], p[5], p[6]
    text = "%s，%s，%s。出土地：%s。%s %s" % (
        name, names.get(int(did), ""), names.get(int(cid), ""),
        prov or "不详", summary or "", desc or "")
    rows.append({"id": int(rid), "name": name, "text": text})

tok = Tokenizer.from_file(os.path.join(D, "tokenizer.json"))
tok.enable_truncation(max_length=512)
tok.enable_padding(length=None)
sess = ort.InferenceSession(os.path.join(D, "model.onnx"), providers=["CPUExecutionProvider"])
inputs = [i.name for i in sess.get_inputs()]

def encode(texts):
    out = []
    for t in texts:
        e = tok.encode(t)
        feeds = {"input_ids": np.array([e.ids], dtype=np.int64),
                 "attention_mask": np.array([e.attention_mask], dtype=np.int64)}
        if "token_type_ids" in inputs:
            feeds["token_type_ids"] = np.zeros((1, len(e.ids)), dtype=np.int64)
        v = sess.run(None, feeds)[0][0][0]
        out.append(v / (np.linalg.norm(v) + 1e-8))
    return np.stack(out).astype(np.float32)

t0 = time.time()
F = encode([r["text"] for r in rows])
np.save(OUT, F)
json.dump([{"id": r["id"], "name": r["name"], "text": r["text"]} for r in rows],
          open(META, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("索引完成: %s, 耗时 %.1fs" % (F.shape, time.time() - t0))