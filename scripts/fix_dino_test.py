p = r"D:\毕业设计\scripts\test_dino.py"
s = open(p, encoding="utf-8").read()
s = s.replace("def tf(img, kind):\n    if kind ==", "def tf(img, kind):\n    img = img.convert('RGB')\n    if kind ==", 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("fixed")