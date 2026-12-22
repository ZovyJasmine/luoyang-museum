p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
NL = chr(10)

# 1) 模型路径与参数
old = """BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'models', 'clip-vit-base-patch32')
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
INAME = SESSION.get_inputs()[0].name"""
assert old in s, "配置块未匹配"
new = """# 视觉编码器：DINOv2-base（768 维，细粒度区分强于 CLIP）
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'models', 'dinov2-base')
BASE = os.path.abspath(BASE)

cfg = json.load(open(os.path.join(BASE, 'preprocessor_config.json'), encoding='utf-8'))
RESIZE = cfg['size']['shortest_edge'] if isinstance(cfg.get('size'), dict) else 256
CROP = cfg['crop_size']['height'] if isinstance(cfg.get('crop_size'), dict) else 224
MEAN = np.array(cfg['image_mean'], dtype=np.float32)
STD = np.array(cfg['image_std'], dtype=np.float32)

META = json.load(open(os.path.join(BASE, 'features_meta.json'), encoding='utf-8'))
FEATS = np.load(os.path.join(BASE, 'features.npy'))          # (63, 768)，已归一化
ITEMS = META['items']
SESSION = ort.InferenceSession(os.path.join(BASE, 'onnx_model.onnx'),
                               providers=['CPUExecutionProvider'])
INAME = SESSION.get_inputs()[0].name"""
s = s.replace(old, new, 1)

# 2) preprocess 用 RESIZE / CROP
s = s.replace("        nw, nh = SIZE, max(SIZE, int(h * SIZE / w))",
              "        nw, nh = RESIZE, max(RESIZE, int(h * RESIZE / w))", 1)
s = s.replace("        nw, nh = max(SIZE, int(w * SIZE / h)), SIZE",
              "        nw, nh = max(RESIZE, int(w * RESIZE / h)), RESIZE", 1)
s = s.replace("    l, t = (nw - SIZE) // 2, (nh - SIZE) // 2",
              "    l, t = (nw - CROP) // 2, (nh - CROP) // 2", 1)
s = s.replace("    a = np.asarray(img.crop((l, t, l + SIZE, t + SIZE)), dtype=np.float32) / 255.0",
              "    a = np.asarray(img.crop((l, t, l + CROP, t + CROP)), dtype=np.float32) / 255.0", 1)

# 3) 输出取 CLS
old3 = "    v = SESSION.run(None, {INAME: preprocess(img)})[0][0]"
new3 = """    out = SESSION.run(None, {INAME: preprocess(img)})[0]
    v = out[0][0] if out.ndim == 3 else out[0]"""
assert old3 in s, "recognize 输出未匹配"
s = s.replace(old3, new3, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("已切换到 DINOv2")