# -*- coding: utf-8 -*-
import os, shutil, datetime, openpyxl
from PIL import Image

D   = r'D:\毕业设计\文物照片'
BK  = r'D:\毕业设计\backup'
DL  = r'D:\毕业设计\build\relic_imgs'
XLS = r'D:\毕业设计\文物资料收集表.xlsx'

ts = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
bkdir = os.path.join(BK, '文物照片-整理前-' + ts)
shutil.copytree(D, bkdir)
print('已备份照片到:', bkdir)

# 补第 61 张
dst = os.path.join(D, '60-三彩天王俑.png')
if not os.path.exists(dst):
    im = Image.open(os.path.join(DL, '61.jpg')).convert('RGB')
    im.save(dst, 'PNG', optimize=True)
    print('补入: 60-三彩天王俑.png', im.size)

ws = openpyxl.load_workbook(XLS, data_only=True).worksheets[0]
fixed = kept = missing = 0
for r in range(2, ws.max_row + 1):
    f = ws.cell(r, 13).value
    p = os.path.join(D, f)
    if not os.path.exists(p):
        print('缺:', f); missing += 1; continue
    im = Image.open(p)
    need = (im.format != 'PNG') or (im.mode == 'CMYK')
    if need:
        out = im.convert('RGB') if im.mode in ('CMYK', 'P') else im
        out.save(p, 'PNG', optimize=True)
        fixed += 1
    else:
        kept += 1
print('转换 %d 张，保持原样 %d 张，缺失 %d 张' % (fixed, kept, missing))