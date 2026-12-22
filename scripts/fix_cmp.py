p = r"D:\毕业设计\scripts\compare_models.py"
s = open(p, encoding="utf-8").read()
s = s.replace('        R = C = int(cfg.get("crop_size") or 224)',
              '        R = C = 224  # CLIP 固定 224，配置里是 dict 形式')
open(p, "w", encoding="utf-8", newline="").write(s)
print("fixed")