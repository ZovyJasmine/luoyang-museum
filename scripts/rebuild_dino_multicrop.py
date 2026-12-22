# -*- coding: utf-8 -*-
"""用「多裁平均」重建 DINOv2 特征库，保持与 app.py 的 preprocess_multi 一致。"""
import json, os, shutil, time
import numpy as np, onnxruntime as ort
from PIL import Image

D = r"D:\毕业设计\build\models\dinov2-base"
PHOTO = r"D:\毕业设计\文物照片"
cfg = json.load(open(os.path.join(D, "preprocessor_config.json"), encoding="utf-8"))
R = cfg["size"]["shortest_edge"]; C = cfg["crop_size"]["height"]
MEAN = np.array(cfg["image_mean"], np.float32); STD = np.array(cfg["image_std"], np.float32)
sess = ort.InferenceSession(os.path.join(D, "onnx_model.onnx"), providers=["CPUExecutionProvider"])
IN = sess.get_inputs()[0].name

def norm_arr(a):
    return ((a - MEAN) / STD).transpose(2, 0, 1)

def multi(path):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    nw, nh = (R, max(R, int(h * R / w))) if w < h else (max(R, int(w * R / h)), R)
    img = img.resize((nw, nh), Image.BICUBIC)
    coords = [((nw - C) // 2, (nh - C) // 2), (0, 0), (nw - C, 0), (0, nh - C), (nw - C, nh - C)]
    maps = [norm_arr(np.asarray(img.crop((x, y, x + C, y + C)), np.float32) / 255.0) for x, y in coords]
    maps.append(norm_arr(np.asarray(img.resize((C, C), Image.BICUBIC), np.float32) / 255.0))
    out = sess.run(None, {IN: np.stack(maps)})[0]
    vecs = out[:, 0, :] if out.ndim == 3 else out
    vecs = vecs / (np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-8)
    v = vecs.mean(axis=0)
    return v / (np.linalg.norm(v) + 1e-8)

feat_path = os.path.join(D, "features.npy")
bak = os.path.join(D, "features_center.npy")
if os.path.exists(feat_path) and not os.path.exists(bak):
    shutil.copy2(feat_path, bak); print("已备份旧特征库 ->", bak)

files = sorted(os.listdir(PHOTO), key=lambda f: int(f.split("-")[0]))
t0 = time.time()
F = np.stack([multi(os.path.join(PHOTO, f)) for f in files]).astype(np.float32)
np.save(feat_path, F)
print("新特征库", F.shape, "耗时 %.1fs" % (time.time() - t0))

meta = json.load(open(os.path.join(D, "features_meta.json"), encoding="utf-8"))
ids = [int(f.split("-")[0]) for f in files]
print("meta 条数", len(meta["items"]), "| ids 对齐:", meta.get("ids") == ids)