# -*- coding: utf-8 -*-
from docx import Document
p = r"C:\Users\Administrator\Desktop\周科研.docx"
d = Document(p)
print("段落数", len(d.paragraphs), "| 表格数", len(d.tables))
print("=" * 60)
for i, para in enumerate(d.paragraphs):
    t = para.text.strip()
    if not t:
        continue
    style = para.style.name if para.style else ""
    print("[%02d][%s] %s" % (i, style, t))