# -*- coding: utf-8 -*-
import json, os, urllib.request
OUT = r'D:\毕业设计\build\models\clip-vit-base-patch32'
for name, url in [
    ('preprocessor_config.json','https://hf-mirror.com/Xenova/clip-vit-base-patch32/raw/main/preprocessor_config.json'),
    ('config.json','https://hf-mirror.com/Xenova/clip-vit-base-patch32/raw/main/config.json')]:
    try:
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        d = urllib.request.urlopen(req, timeout=20).read()
        open(os.path.join(OUT,name),'wb').write(d)
        print('OK', name, len(d), 'bytes')
    except Exception as e:
        print('FAIL', name, str(e)[:60])

# 显示 ONNX 输入输出
import onnxruntime as ort
p = os.path.join(OUT, 'onnx_vision_model.onnx')
s = ort.InferenceSession(p, providers=['CPUExecutionProvider'])
print('\n输入:', [(i.name, i.shape, i.type) for i in s.get_inputs()])
print('输出:', [(o.name, o.shape, o.type) for o in s.get_outputs()])