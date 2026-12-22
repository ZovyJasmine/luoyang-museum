# -*- coding: utf-8 -*-
import openpyxl, shutil, datetime, os
XLS = r'D:\毕业设计\文物资料收集表.xlsx'
bk = os.path.join(r'D:\毕业设计\backup','文物资料收集表-朝代统一前-%s.xlsx'%datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
shutil.copy2(XLS,bk)
MAP = {'商代':'商','夏代':'夏','北宋':'宋'}
wb = openpyxl.load_workbook(XLS); ws = wb.worksheets[0]
n = 0
for r in range(2, ws.max_row+1):
    v = ws.cell(r,4).value
    if v in MAP:
        ws.cell(r,4).value = MAP[v]; n += 1
        print('行%-3d %-24s %s -> %s' % (r, ws.cell(r,2).value, v, MAP[v]))
wb.save(XLS)
print('共修改', n, '条；备份:', bk)