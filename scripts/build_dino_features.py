# -*- coding: utf-8 -*-
import json, os, time
import numpy as np
import onnxruntime as ort
from PIL import Image

D = r"D:\毕业设计\build\models\dinov2-base"
PHOTO = r"D:\毕业设计\文物照片"
cfg = json.load(open(os.path.join(D, "preprocessor_config.json"), encoding="utf-8"))
R = cfg["size"]["shortest_edge"] if isinstance(cfg["size"], dict) else 256
C = cfg["crop_size"]["height"] if isinstance(cfg["crop_size"], dict) else 224
MEAN = np.array(cfg["image_mean"], np.float32)
STD = np.array(cfg["image_std"], np.float32)
sess = ort.InferenceSession(os.path.join(D, "onnx_model.onnx"), providers=["CPUExecutionProvider"])
IN = sess.get_inputs()[0].name

def pp(path):
    """多裁视角：中心 + 四角 + 整图，共 6 个，必须和 app.py 的 preprocess_multi 保持一致。"""
    img = Image.open(path).convert("RGB")
    w, h = img.size
    if w < h: nw, nh = R, max(R, int(h * R / w))
    else: nw, nh = max(R, int(w * R / h)), R
    img = img.resize((nw, nh), Image.BICUBIC)
    coords = [((nw - C) // 2, (nh - C) // 2), (0, 0), (nw - C, 0), (0, nh - C), (nw - C, nh - C)]
    maps = [((np.asarray(img.crop((x, y, x + C, y + C)), np.float32) / 255.0 - MEAN) / STD).transpose(2, 0, 1)
            for x, y in coords]
    maps.append(((np.asarray(img.resize((C, C), Image.BICUBIC), np.float32) / 255.0 - MEAN) / STD).transpose(2, 0, 1))
    return np.stack(maps)

files = sorted(os.listdir(PHOTO), key=lambda f: int(f.split("-")[0]))
ids, feats = [], []
t0 = time.time()
for f in files:
    out = sess.run(None, {IN: pp(os.path.join(PHOTO, f))})[0]
    vecs = out[:, 0, :] if out.ndim == 3 else out
    vecs = vecs / (np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-8)
    v = vecs.mean(axis=0)
    ids.append(int(f.split("-")[0])); feats.append(v / np.linalg.norm(v))
F = np.stack(feats).astype(np.float32)
np.save(os.path.join(D, "features.npy"), F)
print("DINOv2 特征库", F.shape, "耗时 %.1fs" % (time.time() - t0))

# meta 复用现有的（文物信息一样）
old_meta = json.load(open(r"D:\毕业设计\build\models\clip-vit-base-patch32\features_meta.json", encoding="utf-8"))
print("meta 条数", len(old_meta["items"]), "| ids 对齐:", old_meta["ids"] == ids)
json.dump(old_meta, open(os.path.join(D, "features_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)