# -*- coding: utf-8 -*-
import json, os
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

D = r"D:\毕业设计\build\models\bge-small-zh"
F = np.load(os.path.join(D, "relic_index.npy"))
meta = json.load(open(os.path.join(D, "relic_index.json"), encoding="utf-8"))
tok = Tokenizer.from_file(os.path.join(D, "tokenizer.json"))
tok.enable_truncation(max_length=512)
sess = ort.InferenceSession(os.path.join(D, "model.onnx"), providers=["CPUExecutionProvider"])
inputs = [i.name for i in sess.get_inputs()]

def enc(text):
    e = tok.encode(text)
    feeds = {"input_ids": np.array([e.ids], dtype=np.int64),
             "attention_mask": np.array([e.attention_mask], dtype=np.int64)}
    if "token_type_ids" in inputs:
        feeds["token_type_ids"] = np.zeros((1, len(e.ids)), dtype=np.int64)
    v = sess.run(None, feeds)[0][0][0]
    return v / (np.linalg.norm(v) + 1e-8)

QS = ["和丝绸之路有关的文物", "造型奇特的文物", "适合小朋友看的文物",
      "和西域文化交流有关的", "表现女性形象的文物", "有文字的文物"]
for q in QS:
    v = enc("为这个句子生成表示以用于检索相关文章：" + q)
    sims = F @ v
    idx = np.argsort(-sims)[:4]
    print("【%s】" % q)
    for i in idx:
        print("    %.3f  %s" % (sims[i], meta[i]["name"]))