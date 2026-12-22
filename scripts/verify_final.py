# -*- coding: utf-8 -*-
import openpyxl, subprocess
ws = openpyxl.load_workbook(r'D:\毕业设计\文物资料收集表.xlsx', data_only=True).worksheets[0]
DB = ['夏','商','西周','春秋','战国','秦','汉','西汉','东汉','曹魏','西晋','北朝','北魏','隋','唐','宋','金','元','明','清']
bad = [(r, ws.cell(r,2).value, ws.cell(r,4).value) for r in range(2,ws.max_row+1) if ws.cell(r,4).value not in DB]
print('朝代不在字典的:', bad if bad else '无')
print('行/列:', ws.max_row, ws.max_column)

checks = {
  '行5 年份': ws.cell(5,9).value,
  '行6 出土地': ws.cell(6,8).value,
  '行14 简介': ws.cell(14,10).value,
  '行42 简介': ws.cell(42,10).value,
  '行59 名称': ws.cell(59,2).value,
}
for k,v in checks.items(): print(k, '=', v)

no_unit = [r for r in range(2,ws.max_row+1) if ws.cell(r,6).value and '厘米' not in str(ws.cell(r,6).value) and 'cm' not in str(ws.cell(r,6).value).lower()]
print('尺寸仍缺单位:', no_unit if no_unit else '无')
miss = [r for r in range(2,ws.max_row+1) if not (ws.cell(r,10).value and ws.cell(r,11).value)]
print('缺简介/详情:', miss if miss else '无')