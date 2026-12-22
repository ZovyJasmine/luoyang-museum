# -*- coding: utf-8 -*-
import json, os, subprocess
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

D = r"D:\毕业设计\build\models\bge-small-zh"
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
for line in run("SELECT id,name,dynasty_id,category_id,provenance,summary,description,cover_url FROM relic ORDER BY id;").strip().splitlines():
    p = line.split("\t")
    if len(p) < 8:
        continue
    dyn = names.get(int(p[2]), "")
    cat = names.get(int(p[3]), "")
    text = "%s，%s，%s。出土地：%s。%s %s" % (p[1], dyn, cat, p[4] or "不详", p[5] or "", p[6] or "")
    rows.append({"id": int(p[0]), "name": p[1], "dynasty": dyn, "category": cat,
                 "provenance": p[4], "summary": p[5], "coverUrl": p[7], "text": text})

tok = Tokenizer.from_file(os.path.join(D, "tokenizer.json"))
tok.enable_truncation(max_length=512)
sess = ort.InferenceSession(os.path.join(D, "model.onnx"), providers=["CPUExecutionProvider"])
inputs = [i.name for i in sess.get_inputs()]

def enc(t):
    e = tok.encode(t)
    feeds = {"input_ids": np.array([e.ids], dtype=np.int64),
             "attention_mask": np.array([e.attention_mask], dtype=np.int64)}
    if "token_type_ids" in inputs:
        feeds["token_type_ids"] = np.zeros((1, len(e.ids)), dtype=np.int64)
    v = sess.run(None, feeds)[0][0][0]
    return v / (np.linalg.norm(v) + 1e-8)

F = np.stack([enc(r["text"]) for r in rows]).astype(np.float32)
np.save(os.path.join(D, "relic_index.npy"), F)
json.dump(rows, open(os.path.join(D, "relic_index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("索引重建完成", F.shape, "字段:", list(rows[0].keys()))