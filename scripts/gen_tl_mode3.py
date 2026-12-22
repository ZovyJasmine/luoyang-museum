p = r"D:\毕业设计\frontend\src\views\TimelineView.vue"
s = open(p, encoding="utf-8").read()
old = "const mode = ref('dynasty')"
new = ("const modeParam = new URLSearchParams(location.search).get('mode')" + chr(10) +
       "const mode = ref(['dynasty', 'year', 'category'].includes(modeParam) ? modeParam : 'dynasty')")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("ok")