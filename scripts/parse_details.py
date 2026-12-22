# -*- coding: utf-8 -*-
"""把官网 meta 描述解析成 朝代/尺寸/出土地/出土年份/级别（修正版）。"""
import json
import re

DETAILS = r"D:\毕业设计\build\lymuseum_details.json"

LEVEL_WORDS = ["一级文物", "二级文物", "三级文物", "一般文物"]

ERA_FIX = {
    "商代": "商", "夏代": "夏", "唐代": "唐", "宋代": "宋", "金代": "金",
    "元代": "元", "明代": "明", "清代": "清", "秦代": "秦", "隋代": "隋",
    "北宋": "宋", "南宋": "宋",
}


def clean_era(text):
    t = re.split(r"[（(]", text)[0].strip()
    t = re.sub(r"(正始|太和|景明|熙平|神龟|正光|孝昌|武泰|建义|永安|普泰|中兴|太昌|永兴|永熙)\S*$", "", t)
    t = t.replace("二年", "").replace("元年", "").replace("三年", "").strip()
    return ERA_FIX.get(t, t)


def parse(meta):
    t = (meta or "").strip()
    era = size = prov = year = level = ""

    for w in LEVEL_WORDS:
        if w in t:
            level = w
            t = t.replace(w, " ")
            break

    # 去掉开头的文物名（如"彩绘倒立陶俑时代：汉..."）
    t = re.sub(r"^[\u4e00-\u9fa5“”\"]{2,12}(?=时代[:：])", "", t).strip()

    if "时代" in t:
        m = re.search(r"时代[:：]\s*(.+?)(?=尺寸[:：]|来源[:：]|出土时间地点[:：]|出土信息[:：]|出土|$)", t)
        era = clean_era(m.group(1)) if m else ""
        m = re.search(r"尺寸[:：]\s*(.+?)(?=来源[:：]|出土时间地点[:：]|出土信息[:：]|时代[:：]|出土|$)", t)
        size = m.group(1).strip() if m else ""
        m = re.search(r"(?:出土时间地点|出土信息|来源)[:：]\s*(.+)$", t)
        prov = m.group(1).strip() if m else ""
    else:
        # 无标签：第一段是朝代
        m = re.match(r"\s*([^\s（(]+(?:[（(][^）)]*[）)])?)", t)
        if m:
            era = clean_era(m.group(1))
            rest = t[m.end():].strip()
        else:
            rest = t

        # 括号里的尺寸，如（直径23.9，高7.8，足高5.8）
        m = re.search(r"[（(]([^）)]*(?:直径|高|长|宽|径)[^）)]*)[）)]", rest)
        if m:
            size = m.group(1).strip()
            rest = (rest[:m.start()] + " " + rest[m.end():]).strip()

        # 年份 + 出土地
        m = re.search(r"(\d{4})\s*年?(?:(\d{1,2})月)?\s*(.*?)出土", rest)
        if m:
            year = m.group(1) + "年"
            prov = m.group(3).strip()
            before = rest[:m.start()].strip()
            if not size and re.search(r"(高|长|宽|直径|口径|径|厚)", before):
                size = before
        else:
            m = re.search(r"(.*?)(?:出土|$)", rest)
            if m:
                prov = m.group(1).strip()
                if not size and re.search(r"(高|长|宽|直径|口径|径|厚)", prov):
                    size = prov
                    prov = ""

        # 尺寸 + 出土地混在一起（如"高190长297 宽90厘米 1992年12月孟津..."）
        if not size and prov:
            m = re.match(r"(.+?厘米)\s*(.*)$", prov)
            if m:
                size, prov = m.group(1), m.group(2)

    prov = prov.replace("出土", "").strip()
    prov = re.sub(r"^(于|在)", "", prov)
    prov = re.sub(r"^[，,、\s]+|[，,、\s]+$", "", prov)
    year = year or ""
    if not year and prov:
        m = re.search(r"(\d{4})", prov)
        if m:
            year = m.group(1) + "年"
    # 尺寸可能出现在「出土」之后（如"1964年洛阳瀍河区出土   高16厘米"）
    if not size:
        m = re.search(r"((?:高|长|宽|直径|口径|内径|外径|底径|腹径|厚)[^\s。；，]{1,30})", t)
        if m:
            size = m.group(1).strip()

    # 出土地里不要再重复年份和月份
    if year and year in prov:
        prov = prov.replace(year, "")
    prov = re.sub(r"^\s*\d{1,2}\s*月", "", prov)

    return {"era": era, "size": size, "provenance": prov, "year": year, "level": level}


def main():
    rows = json.load(open(DETAILS, encoding="utf-8"))
    for r in rows:
        r.update(parse(r["meta"]))
        print("%2d %-20s | %-8s | %-30s | %-5s | %s | %s"
              % (r["row"], r["name"], r["era"], r["size"], r["year"], r["provenance"], r["level"]))
    json.dump(rows, open(DETAILS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()


