# -*- coding: utf-8 -*-
"""抓取洛阳博物馆典藏精选详情页，保存原始字段。"""
import json
import re
import time
import urllib.request

import openpyxl

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
XLSX = r"D:\毕业设计\文物资料收集表.xlsx"
CATALOG = r"D:\毕业设计\build\lymuseum_catalog.json"
OUT = r"D:\毕业设计\build\lymuseum_details.json"


def norm(s):
    return re.sub(r"[\s\u3000]+", "", str(s or ""))


def load_table_names():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb.worksheets[0]
    rows = []
    for r in range(2, ws.max_row + 1):
        name = ws.cell(r, 2).value
        if name:
            rows.append((r, str(name).strip()))
    return rows


def match(rows, catalog):
    # 按名称建索引，同名按顺序分配
    index = {}
    for it in catalog:
        index.setdefault(norm(it["name"]), []).append(it)

    used = set()
    result = []
    for r, name in rows:
        key = norm(name)
        pool = [x for x in index.get(key, []) if id(x) not in used]
        if not pool and key.endswith("2"):
            pool = [x for x in index.get(key[:-1], []) if id(x) not in used]
        if pool:
            item = pool[0]
            used.add(id(item))
            result.append((r, name, item))
        else:
            result.append((r, name, None))
    return result


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "ignore")


def main():
    catalog = json.load(open(CATALOG, encoding="utf-8"))
    rows = load_table_names()
    pairs = match(rows, catalog)

    details = []
    unmatch = []
    for r, name, item in pairs:
        if item is None:
            unmatch.append((r, name))
            continue
        html = ""
        for _ in range(2):
            try:
                html = fetch(item["url"])
                break
            except Exception:
                time.sleep(1)
        m = re.search(r'<meta\s+content="([^"]*)"\s+name="description"', html)
        meta = m.group(1).strip() if m else ""
        details.append({
            "row": r,
            "name": name,
            "official_name": item["name"],
            "category": item["category"],
            "url": item["url"],
            "meta": meta,
        })
        print("%2d %-22s | %s" % (r, name, meta))
        time.sleep(0.3)

    json.dump(details, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print()
    print("已抓取 %d 条，未匹配 %d 条" % (len(details), len(unmatch)))
    for r, n in unmatch:
        print("  未匹配：行%d %s" % (r, n))


if __name__ == "__main__":
    main()
