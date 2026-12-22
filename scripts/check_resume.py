# -*- coding: utf-8 -*-
from docx import Document
d = Document(r"C:\Users\Administrator\Desktop\周科研-简历-20261126.docx")
cell = d.tables[0].rows[2].cells[0]
for i, p in enumerate(cell.paragraphs[:11]):
    t = p.text.strip()
    if t:
        print("[%d] %s" % (i, t))
print("总计段落", len(cell.paragraphs))