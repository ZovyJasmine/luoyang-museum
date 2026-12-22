# -*- coding: utf-8 -*-
import os, urllib.request, time

BASE = 'https://hf-mirror.com/Xenova/clip-vit-base-patch32/resolve/main/'
OUT  = r'D:\毕业设计\build\models\clip-vit-base-patch32'
os.makedirs(OUT, exist_ok=True)
FILES = ['onnx/vision_model.onnx', 'preprocessor_config.json', 'config.json']

for f in FILES:
    dst = os.path.join(OUT, f.replace('/', '_'))
    if os.path.exists(dst) and os.path.getsize(dst) > 1000:
        print('skip', f, os.path.getsize(dst)//1024//1024, 'MB'); continue
    t0 = time.time()
    urllib.request.urlretrieve(BASE + f, dst)
    print('%-32s %6.1f MB  %4.1fs' % (f, os.path.getsize(dst)/1024/1024, time.time()-t0), flush=True)

import json
cfg = json.load(open(os.path.join(OUT,'preprocessor_config.json'), encoding='utf-8'))
print('\n预处理参数: size=%s crop=%s' % (cfg.get('size'), cfg.get('crop_size')))
print('image_mean:', cfg.get('image_mean'))
print('image_std :', cfg.get('image_std'))