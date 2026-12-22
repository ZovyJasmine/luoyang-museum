# -*- coding: utf-8 -*-
"""CLIP 与 DINOv2 在更难场景下的对比测试。"""
import json, os
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageEnhance, ImageFilter

PHOTO = r"D:\毕业设计\文物照片"
CLIP_D = r"D:\毕业设计\build\models\clip-vit-base-patch32"
DINO_D = r"D:\毕业设计\build\models\dinov2-base"

def make_encoder(kind):
    if kind == "clip":
        cfg = json.load(open(os.path.join(CLIP_D, "preprocessor_config.json"), encoding="utf-8"))
        sess = ort.InferenceSession(os.path.join(CLIP_D, "onnx_vision_model.onnx"), providers=["CPUExecutionProvider"])
        R = C = 224  # CLIP 固定 224，配置里是 dict 形式
        mean = np.array(cfg["image_mean"], np.float32); std = np.array(cfg["image_std"], np.float32)
    else:
        cfg = json.load(open(os.path.join(DINO_D, "preprocessor_config.json"), encoding="utf-8"))
        sess = ort.InferenceSession(os.path.join(DINO_D, "onnx_model.onnx"), providers=["CPUExecutionProvider"])
        R = cfg["size"]["shortest_edge"] if isinstance(cfg["size"], dict) else 256
        C = cfg["crop_size"]["height"] if isinstance(cfg["crop_size"], dict) else 224
        mean = np.array(cfg["image_mean"], np.float32); std = np.array(cfg["image_std"], np.float32)
    name = sess.get_inputs()[0].name
    def enc(img):
        img = img.convert("RGB")
        w, h = img.size
        if w < h: nw, nh = R, max(R, int(h * R / w))
        else: nw, nh = max(R, int(w * R / h)), R
        img = img.resize((nw, nh), Image.BICUBIC)
        l, t = (nw - C) // 2, (nh - C) // 2
        a = np.asarray(img.crop((l, t, l + C, t + C)), dtype=np.float32) / 255.0
        out = sess.run(None, {name: ((a - mean) / std).transpose(2, 0, 1)[None]})[0]
        v = out[0][0] if out.ndim == 3 else out[0]
        return v / np.linalg.norm(v)
    return enc

rng = np.random.default_rng(11)

def t_bg(img):
    img = img.convert("RGB"); w, h = img.size
    color = tuple(int(x) for x in rng.integers(120, 220, 3))
    canvas = Image.new("RGB", (w, h), color)
    s = rng.uniform(.55, .7)
    small = img.resize((max(1, int(w * s)), max(1, int(h * s))))
    canvas.paste(small, ((w - small.width) // 2, (h - small.height) // 2))
    return canvas

def t_crop50(img):
    img = img.convert("RGB"); w, h = img.size
    s = .5
    l = (w - w * s) / 2; t = (h - h * s) / 2
    return img.crop((int(l), int(t), int(l + w * s), int(t + h * s)))

def t_rot30(img):
    return img.convert("RGB").rotate(rng.uniform(25, 35), resample=Image.BICUBIC, expand=False)

def t_photo(img):
    img = img.convert("RGB")
    img = img.rotate(rng.uniform(-15, 15), resample=Image.BICUBIC)
    w, h = img.size
    img = img.crop((int(w * .1), int(h * .1), int(w * .9), int(h * .9)))
    img = ImageEnhance.Brightness(img).enhance(rng.uniform(.75, 1.2))
    img = img.filter(ImageFilter.GaussianBlur(.8))
    return t_bg(img)

TF = {"背景": t_bg, "裁剪50%": t_crop50, "旋转30°": t_rot30, "模拟拍照": t_photo}
files = sorted(os.listdir(PHOTO), key=lambda f: int(f.split("-")[0]))

for kind, label in [("clip", "CLIP ViT-B/32"), ("dino", "DINOv2-base")]:
    enc = make_encoder(kind)
    F = np.stack([enc(Image.open(os.path.join(PHOTO, f))) for f in files]).astype(np.float32)
    print("\n== %s  维度 %d ==" % (label, F.shape[1]))
    print("%-10s %8s %8s" % ("变换", "Top1", "Top3"))
    for tk, fn in TF.items():
        h1 = h3 = 0
        for i, f in enumerate(files):
            q = enc(fn(Image.open(os.path.join(PHOTO, f))))
            order = np.argsort(-(F @ q))[:3]
            h1 += int(order[0] == i); h3 += int(i in order)
        print("%-10s %7.1f%% %7.1f%%" % (tk, h1 / len(files) * 100, h3 / len(files) * 100))