# -*- coding: utf-8 -*-
import zipfile, re
p = r"C:\Users\Administrator\Desktop\周科研.docx"
with zipfile.ZipFile(p) as z:
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
print("含文本框:", "<w:txbxContent>" in xml)
print("正文出现『周科研』:", "周科研" in xml)
m = re.findall(r"<w:t[^>]*>([^<]{1,30})</w:t>", xml)
print("文档前 12 个文本节点:", m[:12])