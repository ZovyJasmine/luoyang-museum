p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = "- site：按出土地/遗址找文物"
new = ("- site：按出土地/遗址找文物" + chr(10) +
       "- semantic：按主题、用途或特征描述找文物（如「和丝绸之路有关的」「造型奇特的」「适合小朋友看的」）")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("提示词已加 semantic 说明")