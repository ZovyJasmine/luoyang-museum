# -*- coding: utf-8 -*-
from docx import Document
d = Document(r"C:\Users\Administrator\Desktop\周科研.docx")
for ti, tb in enumerate(d.tables):
    print("=== 表格 %d：%d 行 x %d 列 ===" % (ti, len(tb.rows), len(tb.columns)))
    for ri, row in enumerate(tb.rows):
        for ci, cell in enumerate(row.cells):
            txt = cell.text.strip()
            if txt:
                print("--- 行%d 列%d ---" % (ri, ci))
                print(txt)