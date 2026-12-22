p = r"D:\毕业设计\frontend\src\views\HomeView.vue"
s = open(p, encoding="utf-8").read()

start = s.index("    <!-- 每日一物 -->")
end = s.index("</section>", start) + len("</section>")
block = s[start:end]
s = s[:start] + s[end:].lstrip(chr(10))

pos = s.index("    <!-- 三大功能 -->")
s = s[:pos] + block + chr(10) + chr(10) + s[pos:]

s = s.replace('    <section v-if="daily" class="container block">',
              '    <section v-if="daily" class="container daily-wrap">', 1)

s = s.replace(""".features {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px;
  margin-top: -30px; position: relative; z-index: 5;
}""", """.daily-wrap {
  margin-top: -30px; position: relative; z-index: 6;
}

.features {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px;
  margin-top: 42px;
}""", 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("每日一物已上移")