# -*- coding: utf-8 -*-
"""用 CLIP 视觉编码器为 63 张馆藏图建立特征库。"""
import json, os, time
import numpy as np
import onnxruntime as ort
from PIL import Image

OUT   = r'D:\毕业设计\build\models\clip-vit-base-patch32'
PHOTO = r'D:\毕业设计\文物照片'
MODEL = os.path.join(OUT, 'onnx_vision_model.onnx')

cfg = json.load(open(os.path.join(OUT, 'preprocessor_config.json'), encoding='utf-8'))
SIZE = cfg.get('crop_size') or cfg.get('size') or 224
if isinstance(SIZE, dict): SIZE = SIZE.get('height', 224)
MEAN = np.array(cfg['image_mean'], dtype=np.float32)
STD  = np.array(cfg['image_std'], dtype=np.float32)
print('crop', SIZE, '| mean', MEAN.round(3), '| std', STD.round(3))

def preprocess(path):
    img = Image.open(path).convert('RGB')
    w, h = img.size
    if w < h: nw, nh = SIZE, max(SIZE, int(h * SIZE / w))
    else:     nw, nh = max(SIZE, int(w * SIZE / h)), SIZE
    img = img.resize((nw, nh), Image.BICUBIC)
    l, t = (nw - SIZE)//2, (nh - SIZE)//2
    img = img.crop((l, t, l + SIZE, t + SIZE))
    a = np.asarray(img, dtype=np.float32) / 255.0
    a = (a - MEAN) / STD
    return a.transpose(2, 0, 1)

sess = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
iname = sess.get_inputs()[0].name

ids, feats = [], []
files = sorted(os.listdir(PHOTO), key=lambda f: int(f.split('-')[0]))
t0 = time.time()
for f in files:
    rid = int(f.split('-')[0])
    x = preprocess(os.path.join(PHOTO, f))[None]
    v = sess.run(None, {iname: x})[0][0]
    v = v / np.linalg.norm(v)
    ids.append(rid); feats.append(v)

F = np.stack(feats).astype(np.float32)
np.save(os.path.join(OUT, 'features.npy'), F)
json.dump({'ids': ids, 'files': files, 'dim': int(F.shape[1])},
          open(os.path.join(OUT, 'features_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('特征库完成: %s, 耗时 %.1fs, 平均 %.2fs/张'
      % (F.shape, time.time()-t0, (time.time()-t0)/len(files)))
print('每行是否已归一化:', float(np.linalg.norm(F[0])))