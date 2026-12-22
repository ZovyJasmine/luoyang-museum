# -*- coding: utf-8 -*-
import os, openpyxl
from PIL import Image
SRC_XLSX = r'D:\毕业设计\文物资料收集表.xlsx'
IMG_DIR  = r'D:\毕业设计\文物照片'
DL_DIR   = r'D:\毕业设计\build\relic_imgs'
ws = openpyxl.load_workbook(SRC_XLSX, data_only=True).worksheets[0]
ok, skip, fail = [], [], []
for r in range(45, 65):
    fname = ws.cell(r,13).value
    src = None
    for ext in ('.jpg','.png'):
        p = os.path.join(DL_DIR, '%d%s' % (r, ext))
        if os.path.exists(p): src = p; break
    dst = os.path.join(IMG_DIR, fname)
    if os.path.exists(dst): skip.append(fname); continue
    if not src: fail.append((r, fname)); continue
    im = Image.open(src)
    if im.mode in ('CMYK','P'): im = im.convert('RGB')
    im.save(dst, 'PNG')
    ok.append((fname, im.size, os.path.getsize(dst)//1024))
print('新写入 %d 张：' % len(ok))
for f,s,kb in ok: print('  %-34s %-12s %dKB' % (f, s, kb))
print('已存在跳过:', len(skip))
print('缺失:', fail)
print('目录照片总数:', len([f for f in os.listdir(IMG_DIR) if f.lower().endswith(('.png','.jpg','.jpeg'))]))