# -*- coding: utf-8 -*-
import os
os.makedirs(r'D:\毕业设计\ai-service', exist_ok=True)
code = r'''# -*- coding: utf-8 -*-
"""
拍照识别服务（CLIP 视觉特征比对）。

- 启动时加载 ONNX 视觉编码器和 63 件馆藏文物的特征库
- POST /recognize：上传一张图片，返回最相似的 5 件文物
- 端口 8081，供 Spring Boot 后端内部调用

运行：
    set PYTHONPATH=D:\毕业设计\.pylibs
    python app.py
"""
import io
import json
import os

import numpy as np
import onnxruntime as ort
from PIL import Image
from flask import Flask, jsonify, request

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'models', 'clip-vit-base-patch32')
BASE = os.path.abspath(BASE)

cfg = json.load(open(os.path.join(BASE, 'preprocessor_config.json'), encoding='utf-8'))
SIZE = cfg.get('crop_size') or cfg.get('size') or 224
if isinstance(SIZE, dict):
    SIZE = SIZE.get('height', 224)
MEAN = np.array(cfg['image_mean'], dtype=np.float32)
STD = np.array(cfg['image_std'], dtype=np.float32)

META = json.load(open(os.path.join(BASE, 'features_meta.json'), encoding='utf-8'))
FEATS = np.load(os.path.join(BASE, 'features.npy'))          # (63, 512)，已归一化
ITEMS = META['items']
SESSION = ort.InferenceSession(os.path.join(BASE, 'onnx_vision_model.onnx'),
                               providers=['CPUExecutionProvider'])
INAME = SESSION.get_inputs()[0].name

app = Flask(__name__)


@app.after_request
def add_cors(resp):
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Access-Control-Allow-Headers'] = '*'
    resp.headers['Access-Control-Allow-Methods'] = '*'
    return resp


def preprocess(img):
    img = img.convert('RGB')
    w, h = img.size
    if w < h:
        nw, nh = SIZE, max(SIZE, int(h * SIZE / w))
    else:
        nw, nh = max(SIZE, int(w * SIZE / h)), SIZE
    img = img.resize((nw, nh), Image.BICUBIC)
    l, t = (nw - SIZE) // 2, (nh - SIZE) // 2
    a = np.asarray(img.crop((l, t, l + SIZE, t + SIZE)), dtype=np.float32) / 255.0
    return ((a - MEAN) / STD).transpose(2, 0, 1)[None]


@app.get('/health')
def health():
    return jsonify({'code': 200, 'msg': 'ok', 'data': {'items': len(ITEMS), 'dim': int(FEATS.shape[1])}})


@app.post('/recognize')
def recognize():
    f = request.files.get('file')
    if f is None:
        return jsonify({'code': 400, 'msg': '没有收到图片文件', 'data': None}), 400
    try:
        img = Image.open(io.BytesIO(f.read()))
    except Exception:
        return jsonify({'code': 400, 'msg': '图片无法识别，请换一张', 'data': None}), 400

    v = SESSION.run(None, {INAME: preprocess(img)})[0][0]
    v = v / (np.linalg.norm(v) + 1e-8)
    sims = FEATS @ v
    order = np.argsort(-sims)[:5]
    data = []
    for idx in order:
        it = ITEMS[int(idx)]
        data.append({
            'id': it['id'],
            'name': it['name'],
            'coverUrl': it['cover'],
            'score': round(float(sims[int(idx)]), 4),
        })
    return jsonify({'code': 200, 'msg': 'success', 'data': data})


if __name__ == '__main__':
    print('特征库: %d 件, 维度 %d' % (len(ITEMS), FEATS.shape[1]), flush=True)
    app.run(host='0.0.0.0', port=8081, threaded=True)
'''
open(r'D:\毕业设计\ai-service\app.py', 'w', encoding='utf-8', newline='').write(code)
print('ai-service/app.py 已生成')