# -*- coding: utf-8 -*-
import json, os
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

D = r"D:\毕业设计\build\models\bge-small-zh"
tok = Tokenizer.from_file(os.path.join(D, "tokenizer.json"))
tok.enable_truncation(max_length=512)
tok.enable_padding(length=None)

sess = ort.InferenceSession(os.path.join(D, "model.onnx"), providers=["CPUExecutionProvider"])
print("输入:", [(i.name, i.shape) for i in sess.get_inputs()])
print("输出:", [(o.name, o.shape) for o in sess.get_outputs()])

def encode(text):
    e = tok.encode(text)
    feeds = {"input_ids": np.array([e.ids], dtype=np.int64),
             "attention_mask": np.array([e.attention_mask], dtype=np.int64)}
    names = [i.name for i in sess.get_inputs()]
    if "token_type_ids" in names:
        feeds["token_type_ids"] = np.zeros((1, len(e.ids)), dtype=np.int64)
    out = sess.run(None, feeds)[0]
    v = out[0][0]  # [CLS]
    return v / (np.linalg.norm(v) + 1e-8)

a = encode("为这个句子生成表示以用于检索相关文章：唐三彩")
b = encode("唐代三彩马，鞍鞯齐备")
c = encode("商代青铜方罍")
print("维度", a.shape)
print("唐三彩 vs 三彩马 %.3f" % float(a @ b))
print("唐三彩 vs 青铜罍 %.3f" % float(a @ c))