# -*- coding: utf-8 -*-
import json, os
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageEnhance, ImageFilter

D = r"D:\毕业设计\build\models\dinov2-base"
PHOTO = r"D:\毕业设计\文物照片"
cfg = json.load(open(os.path.join(D, "preprocessor_config.json"), encoding="utf-8"))
R = 256; C = 224
MEAN = np.array(cfg["image_mean"], dtype=np.float32)
STD = np.array(cfg["image_std"], dtype=np.float32)
sess = ort.InferenceSession(os.path.join(D, "onnx_model.onnx"), providers=["CPUExecutionProvider"])
IN = sess.get_inputs()[0].name

def pp(img):
    img = img.convert("RGB")
    w, h = img.size
    if w < h: nw, nh = R, max(R, int(h * R / w))
    else: nw, nh = max(R, int(w * R / h)), R
    img = img.resize((nw, nh), Image.BICUBIC)
    l, t = (nw - C) // 2, (nh - C) // 2
    a = np.asarray(img.crop((l, t, l + C, t + C)), dtype=np.float32) / 255.0
    return ((a - MEAN) / STD).transpose(2, 0, 1)[None]

def emb(img):
    v = sess.run(None, {IN: pp(img)})[0][0][0]
    return v / np.linalg.norm(v)

files = sorted(os.listdir(PHOTO), key=lambda f: int(f.split("-")[0]))
F = np.stack([emb(Image.open(os.path.join(PHOTO, f))) for f in files]).astype(np.float32)
print("特征库", F.shape)

# 变换鲁棒性
rng = np.random.default_rng(7)
def tf(img, kind):
    img = img.convert('RGB')
    if kind == "rotate": return img.rotate(rng.uniform(-10, 10), resample=Image.BICUBIC, expand=False)
    if kind == "crop":
        w, h = img.size; s = rng.uniform(.75, .9)
        l = rng.uniform(0, w * (1 - s)); t = rng.uniform(0, h * (1 - s))
        return img.crop((int(l), int(t), int(l + w * s), int(t + h * s)))
    if kind == "light":
        img = ImageEnhance.Brightness(img).enhance(rng.uniform(.7, 1.3))
        return ImageEnhance.Contrast(img).enhance(rng.uniform(.8, 1.2))
    if kind == "blur": return img.filter(ImageFilter.GaussianBlur(rng.uniform(.8, 1.6)))
    if kind == "noise":
        a = np.asarray(img, dtype=np.float32) + rng.normal(0, 10, (img.size[1], img.size[0], 3))
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img = img.rotate(rng.uniform(-8, 8), resample=Image.BICUBIC)
    w, h = img.size
    img = img.crop((int(w * .07), int(h * .07), int(w * .93), int(h * .93)))
    img = ImageEnhance.Brightness(img).enhance(rng.uniform(.85, 1.15))
    return img.filter(ImageFilter.GaussianBlur(.6))

kinds = ["rotate", "crop", "light", "blur", "noise", "combo"]
stat = {k: [0, 0] for k in kinds}
for i, f in enumerate(files):
    base = Image.open(os.path.join(PHOTO, f))
    for k in kinds:
        q = emb(tf(base, k))
        order = np.argsort(-(F @ q))[:3]
        stat[k][0] += int(order[0] == i)
        stat[k][1] += int(i in order)
print("%-8s %8s %8s" % ("变换", "Top1", "Top3"))
for k in kinds:
    a, b = stat[k]
    print("%-8s %7.1f%% %7.1f%%" % (k, a / len(files) * 100, b / len(files) * 100))
tot1 = sum(v[0] for v in stat.values()); tot3 = sum(v[1] for v in stat.values()); n = len(files) * len(kinds)
print("合计 Top1 %.1f%% Top3 %.1f%% (共 %d 次)" % (tot1 / n * 100, tot3 / n * 100, n))