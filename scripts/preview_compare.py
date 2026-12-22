# -*- coding: utf-8 -*-
"""同一件文物，三种行高的真实比例对比图。"""
import openpyxl
from PIL import Image, ImageDraw, ImageFont

ws = openpyxl.load_workbook(r'D:\毕业设计\build\预览-行高250.xlsx', data_only=True).worksheets[0]
ROW = 2
COLS = [(2,'文物名称',27.9),(10,'一句话简介',33.7),(11,'详细介绍',81.8)]
SCALE = 1.3
U = 7*SCALE
PT = 96/72*SCALE

font  = ImageFont.truetype(r'C:\Windows\Fonts\simsun.ttc', int(11*96/72*SCALE))
label = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', int(15*SCALE))

def wrap(text,maxw):
    lines,cur=[],''
    for ch in str(text or ''):
        if ch=='\n': lines.append(cur);cur='';continue
        if font.getlength(cur+ch)>maxw and cur: lines.append(cur);cur=ch
        else: cur+=ch
    lines.append(cur); return lines

widths=[int(w*U) for _,_,w in COLS]
W=sum(widths)+2
heights=[('250 pt',250),('180 pt',180),('130 pt',130)]
H=sum(int(h*PT)+42 for _,h in heights)+10
img=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(img)
y=5
for name,h in heights:
    rowh=int(h*PT)
    d.text((4,y), '行高 %s'%name, fill='#B03A2E', font=label)
    y+=26
    x=1
    for (c,title,wgt),wd in zip(COLS,widths):
        d.rectangle([x,y,x+wd,y+rowh], outline='#C8C8C8')
        lines=wrap(ws.cell(ROW,c).value, wd-10)
        lh=font.size*1.35
        ty=y+(rowh-len(lines)*lh)/2
        for ln in lines:
            d.text((x+5,ty),ln,fill='#222222',font=font); ty+=lh
        x+=wd
    y+=rowh+16
img.save(r'D:\毕业设计\build\效果-行高对比.png')
print('saved',img.size)