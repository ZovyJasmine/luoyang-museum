# -*- coding: utf-8 -*-
import openpyxl, re, json
from collections import Counter

XLS = r'D:\毕业设计\文物资料收集表.xlsx'
DET = r'D:\毕业设计\build\lymuseum_details.json'
ws = openpyxl.load_workbook(XLS, data_only=True).worksheets[0]
hdr = [ws.cell(1,c).value for c in range(1, ws.max_column+1)]
C = {h:i+1 for i,h in enumerate(hdr)}
rows = []
for r in range(2, ws.max_row+1):
    rows.append({h: ws.cell(r, C[h]).value for h in hdr} | {'_r': r})

def g(x): return '' if x is None else str(x).strip()

print('=== 1. 基础字段分布 ===')
for col in ['朝代','文物分类','文物级别(一级/二级/三级)']:
    print(col, dict(Counter(g(x[col]) for x in rows)))

print('\n=== 2. 编号检查 ===')
nos = [g(x['文物编号']) for x in rows]
bad = [x['_r'] for x,n in zip(rows,nos) if not re.fullmatch(r'LYB-\d{7}', n)]
print('格式异常:', bad)
seq = [int(n.split('-')[1]) for n in nos if re.fullmatch(r'LYB-\d{7}', n)]
print('是否 1..%d 连续:'%len(seq), seq == list(range(1, len(seq)+1)))
print('重复:', [k for k,v in Counter(nos).items() if v>1])

print('\n=== 3. 尺寸/重量 ===')
for x in rows:
    d = g(x['尺寸'])
    if not d: print('  无尺寸:', x['_r'], x['文物名称'])
    elif '厘米' not in d and 'cm' not in d.lower():
        print('  尺寸无单位:', x['_r'], x['文物名称'], '|', d)
w = Counter()
for x in rows:
    s = g(x['重量(选填)'])
    if s:
        m = re.search(r'(克|千克|公斤|吨|g|kg)', s)
        w[m.group(1) if m else '无单位'] += 1
print('  重量单位分布:', dict(w))

print('\n=== 4. 年份合理性 ===')
for x in rows:
    y = g(x['出土年份'])
    if y:
        m = re.search(r'(\d{4})', y)
        if not m or not (1900 <= int(m.group(1)) <= 2026):
            print('  异常年份:', x['_r'], x['文物名称'], y)
    elif g(x['出土地']) and '采集' not in g(x['出土地']) and '拨交' not in g(x['出土地']):
        pass

print('\n=== 5. 简介/详情与「朝代」冲突 ===')
ERA = ['夏','商','西周','春秋','战国','秦','西汉','东汉','曹魏','西晋','北魏','隋','唐','宋','金','元','明','清','汉','北朝','魏晋']
for x in rows:
    era = g(x['朝代'])
    txt = g(x['一句话简介']) + g(x['详细介绍(可另附Word)'])
    for e in ['唐','宋','元','明','清','秦','隋','夏','商','周','汉','魏','晋','南北朝','北朝']:
        if e in txt and e not in era and era not in (e, e+'代'):
            print('  可能冲突:', x['_r'], x['文物名称'], '字段=', era, '文中出现=', e)
            break