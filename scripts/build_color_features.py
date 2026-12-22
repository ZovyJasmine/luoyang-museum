# -*- coding: utf-8 -*-
"""生成颜色特征库 color_features.npy（与 app.py 的 color_feature 完全一致）"""
import json, os, time
import numpy as np
from PIL import Image

D = r"D:\毕业设计\build\models\dinov2-base"
PHOTO = r"D:\毕业设计\文物照片"
cfg = json.load(open(os.path.join(D, "preprocessor_config.json"), encoding="utf-8"))
R = cfg["size"]["shortest_edge"]; C = cfg["crop_size"]["height"]

def views(img):
    img = img.convert("RGB"); w, h = img.size
    nw, nh = (R, max(R, int(h*R/w))) if w < h else (max(R, int(w*R/h)), R)
    img = img.resize((nw, nh), Image.BICUBIC)
    coords = [((nw-C)//2, (nh-C)//2), (0,0), (nw-C,0), (0,nh-C), (nw-C,nh-C)]
    vs = [np.asarray(img.crop((x, y, x+C, y+C)), np.uint8) for x, y in coords]
    vs.append(np.asarray(img.resize((C, C), Image.BICUBIC), np.uint8))
    return vs

def color_of(vs, nb_h=18, nb_s=4, pw=2.0):
    hist = np.zeros(nb_h*nb_s, np.float64)
    for v in vs:
        hsv = np.asarray(Image.fromarray(v).convert("HSV"), np.float32)
        hb = (hsv[...,0]*nb_h//256).astype(np.int32).ravel()
        sb = (hsv[...,1]*nb_s//256).astype(np.int32).ravel()
        w = ((hsv[...,1]/255.0)**pw).ravel()
        hist += np.bincount(hb*nb_s+sb, weights=w, minlength=nb_h*nb_s)
    hist /= (hist.sum()+1e-8)
    h = np.sqrt(hist)
    return h / (np.linalg.norm(h)+1e-8)

files = sorted(os.listdir(PHOTO), key=lambda f: int(f.split("-")[0]))
t0 = time.time()
FC = np.stack([color_of(views(Image.open(os.path.join(PHOTO, f)))) for f in files]).astype(np.float32)
np.save(os.path.join(D, "color_features.npy"), FC)
print("颜色特征库", FC.shape, "耗时 %.1fs" % (time.time()-t0))
print("每行 L2 范数:", np.round(np.linalg.norm(FC, axis=1)[:3], 4))