p = r"D:\毕业设计\frontend\src\views\HomeView.vue"
s = open(p, encoding="utf-8").read()
old = ".daily-wrap {\n  margin-top: -30px; position: relative; z-index: 6;\n}"
new = ".daily-wrap {\n  margin-top: 24px;\n}"
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已调整每日一物上边距")