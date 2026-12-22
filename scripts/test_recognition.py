# -*- coding: utf-8 -*-
"""模拟手机拍照（旋转/裁剪/调光/模糊/噪声），测试识别 Top1/Top3 命中率。"""
import json, os
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageEnhance, ImageFilter

OUT   = r'D:\毕业设计\build\models\clip-vit-base-patch32'
PHOTO = r'D:\毕业设计\文物照片'
cfg = json.load(open(os.path.join(OUT,'preprocessor_config.json'), encoding='utf-8'))
SIZE = 224
MEAN = np.array(cfg['image_mean'], dtype=np.float32)
STD  = np.array(cfg['image_std'], dtype=np.float32)
F    = np.load(os.path.join(OUT,'features.npy'))
meta = json.load(open(os.path.join(OUT,'features_meta.json'), encoding='utf-8'))
sess = ort.InferenceSession(os.path.join(OUT,'onnx_vision_model.onnx'), providers=['CPUExecutionProvider'])
iname = sess.get_inputs()[0].name

def pp(img):
    w,h = img.size
    if w<h: nw,nh = SIZE, max(SIZE,int(h*SIZE/w))
    else:  nw,nh = max(SIZE,int(w*SIZE/h)), SIZE
    img = img.resize((nw,nh), Image.BICUBIC)
    l,t = (nw-SIZE)//2,(nh-SIZE)//2
    a = np.asarray(img.crop((l,t,l+SIZE,t+SIZE)), dtype=np.float32)/255.0
    return ((a-MEAN)/STD).transpose(2,0,1)[None]

def embed(img):
    v = sess.run(None,{iname:pp(img)})[0][0]
    return v/np.linalg.norm(v)

def transform(img, kind, rng):
    if kind=='rotate':   return img.rotate(rng.uniform(-10,10), resample=Image.BICUBIC, expand=False)
    if kind=='crop':
        w,h=img.size; s=rng.uniform(.75,.9)
        l=rng.uniform(0,w*(1-s)); t=rng.uniform(0,h*(1-s))
        return img.crop((int(l),int(t),int(l+w*s),int(t+h*s)))
    if kind=='light':
        img=ImageEnhance.Brightness(img).enhance(rng.uniform(.7,1.3))
        return ImageEnhance.Contrast(img).enhance(rng.uniform(.8,1.2))
    if kind=='blur':     return img.filter(ImageFilter.GaussianBlur(rng.uniform(.8,1.6)))
    if kind=='noise':
        a=np.asarray(img,dtype=np.float32)+np.random.normal(0,10,(img.size[1],img.size[0],3))
        return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    if kind=='combo':
        img=img.rotate(rng.uniform(-8,8), resample=Image.BICUBIC)
        w,h=img.size; s=.85
        img=img.crop((int(w*.07),int(h*.07),int(w*.93),int(h*.93)))
        img=ImageEnhance.Brightness(img).enhance(rng.uniform(.85,1.15))
        return img.filter(ImageFilter.GaussianBlur(.6))

rng = np.random.default_rng(7)
kinds = ['rotate','crop','light','blur','noise','combo']
stats = {k:{'top1':0,'top3':0,'n':0} for k in kinds}
miss = []

for i,f in enumerate(meta['files']):
    base = Image.open(os.path.join(PHOTO,f)).convert('RGB')
    for k in kinds:
        q = embed(transform(base,k,rng))
        sims = F @ q
        order = np.argsort(-sims)[:3]
        stats[k]['n']+=1
        hit1 = (order[0]==i); hit3 = (i in order)
        stats[k]['top1']+=int(hit1); stats[k]['top3']+=int(hit3)
        if not hit3: miss.append((k,f,meta['ids'][order[0]],round(float(sims[order[0]]),3)))

print('%-8s %8s %8s' % ('变换','Top1','Top3'))
for k in kinds:
    s=stats[k]
    print('%-8s %7.1f%% %7.1f%%' % (k, s['top1']/s['n']*100, s['top3']/s['n']*100))
tot_n=sum(stats[k]['n'] for k in kinds); tot1=sum(stats[k]['top1'] for k in kinds); tot3=sum(stats[k]['top3'] for k in kinds)
print('\n合计: Top1 %.1f%%  Top3 %.1f%%  (共 %d 次)' % (tot1/tot_n*100, tot3/tot_n*100, tot_n))
print('Top3 未命中样例:', miss[:5])