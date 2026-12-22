# -*- coding: utf-8 -*-
"""按 Excel 的列宽(字符)/行高(pt)真实比例，渲染表格局部效果图。"""
import openpyxl
from PIL import Image, ImageDraw, ImageFont

ws = openpyxl.load_workbook(r'D:\毕业设计\build\预览-行高250.xlsx', data_only=True).worksheets[0]

ROWS = [2,3,4,5]
COLS = [(1,'序号',9),(2,'文物名称',27.9),(10,'一句话简介',33.7),(11,'详细介绍',81.8)]
H_PT = 250

SCALE = 1.6                      # 放大，便于看清
PX_PER_UNIT = 7 * SCALE          # Excel 列宽 1 单位 ≈ 7px @96dpi
PX_PER_PT   = 96/72 * SCALE
font = ImageFont.truetype(r'C:\Windows\Fonts\simsun.ttc', int(11*96/72*SCALE))
fh   = ImageFont.truetype(r'C:\Windows\Fonts\simsun.ttc', int(11*96/72*SCALE))

def wrap(text, maxw):
    lines, cur = [], ''
    for ch in str(text or ''):
        if ch == '\n':
            lines.append(cur); cur = ''; continue
        if font.getlength(cur + ch) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    lines.append(cur)
    return lines

widths = [int(w*PX_PER_UNIT) for _,_,w in COLS]
rowh = int(H_PT*PX_PER_PT)
W = sum(widths) + 2
H = rowh*(len(ROWS)+1) + 2
img = Image.new('RGB',(W,H),'white')
d = ImageDraw.Draw(img)

# 表头
x = 1
y = 1
for (c,title,wgt),wd in zip(COLS,widths):
    d.rectangle([x,y,x+wd,y+rowh], outline='#B7B7B7')
    lines = wrap(title, wd-10)
    ty = y + (rowh - len(lines)*font.size*1.35)/2
    for ln in lines:
        d.text((x+5, ty), ln, fill='black', font=font); ty += font.size*1.35
    x += wd
y += rowh

for r in ROWS:
    x = 1
    for (c,title,wgt),wd in zip(COLS,widths):
        d.rectangle([x,y,x+wd,y+rowh], outline='#D0D0D0')
        lines = wrap(ws.cell(r,c).value, wd-10)
        lh = font.size*1.35
        ty = y + (rowh - len(lines)*lh)/2
        for ln in lines:
            d.text((x+5, ty), ln, fill='#222222', font=font); ty += lh
        x += wd
    y += rowh

img.save(r'D:\毕业设计\build\效果-行高250.png')
print('saved', img.size, '行高250pt ->', rowh, 'px')