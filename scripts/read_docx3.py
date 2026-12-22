# -*- coding: utf-8 -*-
from docx import Document
d = Document(r"C:\Users\Administrator\Desktop\周科研.docx")
for i, s in enumerate(d.sections):
    h = " | ".join(p.text.strip() for p in s.header.paragraphs if p.text.strip())
    f = " | ".join(p.text.strip() for p in s.footer.paragraphs if p.text.strip())
    print("节%d 页眉=[%s] 页脚=[%s]" % (i, h, f))
# 检查所有段落（含空）与首段样式
print("---- 前 3 段 ----")
for p in d.paragraphs[:3]:
    print(repr(p.text), p.style.name)
# 统计字数
total = sum(len(p.text) for p in d.paragraphs) + sum(len(c.text) for t in d.tables for r in t.rows for c in r.cells)
print("总字符数", total)