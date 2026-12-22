# -*- coding: utf-8 -*-
"""把官网抓到的数据回填到收集表，只填空单元格。"""
import json
import shutil
from datetime import datetime

import openpyxl

XLSX = r"D:\毕业设计\文物资料收集表.xlsx"
DETAILS = r"D:\毕业设计\build\lymuseum_details.json"

# 表头 -> 官网字段
FIELD_MAP = {
    "朝代": "era",
    "尺寸": "size",
    "出土地": "provenance",
    "出土年份": "year",
    "文物级别(一级/二级/三级)": "level",
}


def main():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(XLSX, r"D:\毕业设计\backup\文物资料收集表-回填前-%s.xlsx" % stamp)

    details = {d["row"]: d for d in json.load(open(DETAILS, encoding="utf-8"))}

    wb = openpyxl.load_workbook(XLSX)
    ws = wb.worksheets[0]
    hdr = {str(c.value).strip(): c.column for c in ws[1] if c.value}

    filled = {k: 0 for k in FIELD_MAP}
    conflicts = []

    for row, d in details.items():
        for header, key in FIELD_MAP.items():
            value = (d.get(key) or "").strip()
            if not value:
                continue
            col = hdr.get(header)
            if not col:
                continue
            cell = ws.cell(row, col)
            current = (str(cell.value).strip() if cell.value is not None else "")
            if current == "":
                cell.value = value
                filled[header] += 1
            elif current != value:
                conflicts.append((row, d["name"], header, current, value))

    wb.save(XLSX)

    print("回填完成：")
    for k, v in filled.items():
        print("  %-10s +%d" % (k, v))
    print()
    if conflicts:
        print("与官网不一致（保留你原来的值，未修改）：")
        for row, name, header, cur, off in conflicts:
            print("  行%d %-18s %-8s 原值=%s | 官网=%s" % (row, name, header, cur, off))
    else:
        print("没有冲突。")


if __name__ == "__main__":
    main()
