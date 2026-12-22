# -*- coding: utf-8 -*-
import openpyxl, json
from collections import Counter
ws = openpyxl.load_workbook(r'D:\毕业设计\文物资料收集表.xlsx', data_only=True).worksheets[0]
det = {x['row']: x for x in json.load(open(r'D:\毕业设计\build\lymuseum_details.json', encoding='utf-8'))}

print('=== A. 朝代值与数据库字典比对 ===')
DB = ['夏','商','西周','春秋','战国','秦','西汉','东汉','曹魏','西晋','北魏','隋','唐','宋','金','元','明','清']
bad = []
for r in range(2, ws.max_row+1):
    v = ws.cell(r,4).value
    if v not in DB: bad.append((r, ws.cell(r,2).value, v))
print('库里没有的朝代写法:', len(bad))
for x in bad: print('  行%-3s %-22s %s' % x)

print('\n=== B. 官网分类 vs 表格分类 ===')
diff = []
for r in range(2, ws.max_row+1):
    d = det.get(r, {})
    oc, tc = d.get('category',''), ws.cell(r,5).value
    if oc and oc != tc: diff.append((r, ws.cell(r,2).value, tc, oc))
print('不一致:', len(diff))
for x in diff: print('  行%-3s %-24s 表格=%-8s 官网=%s' % x)

print('\n=== C. 官网「时代」原文 vs 表格朝代 ===')
for r in range(2, ws.max_row+1):
    d = det.get(r, {})
    if d.get('era') and d['era'] != ws.cell(r,4).value:
        print('  行%-3s %-24s 表格=%-6s 官网原文=%s' % (r, ws.cell(r,2).value, ws.cell(r,4).value, d['era']))

print('\n=== D. 官网「尺寸」vs 表格尺寸（仅列差异）===')
for r in range(2, ws.max_row+1):
    d = det.get(r, {})
    a = str(ws.cell(r,6).value or '').replace(' ','').replace('，',',')
    b = str(d.get('size','')).replace(' ','').replace('，',',')
    if b and a != b:
        print('  行%-3s %-24s\n      表格: %s\n      官网: %s' % (r, ws.cell(r,2).value, ws.cell(r,6).value, d['size']))