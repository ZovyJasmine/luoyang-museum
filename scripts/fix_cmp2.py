p = r"D:\毕业设计\scripts\compare_models.py"
s = open(p, encoding="utf-8").read()
old = "        v = sess.run(None, {name: ((a - mean) / std).transpose(2, 0, 1)[None]})[0][0][0]"
new = ("        out = sess.run(None, {name: ((a - mean) / std).transpose(2, 0, 1)[None]})[0]" + chr(10) +
       "        v = out[0][0] if out.ndim == 3 else out[0]")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("fixed")