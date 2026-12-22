# -*- coding: utf-8 -*-
"""抓取洛阳博物馆官网「典藏精选」的藏品目录与详情。

只抓公开页面，请求之间加延时，避免给对方服务器造成压力。
"""
import json
import re
import time
import urllib.request

BASE = "https://www.lymuseum.cn"
CATEGORIES = [
    ("青铜器", "/qingtongqi/"),
    ("瓷器", "/ciqi2/"),
    ("玉器", "/yuqi/"),
    ("佛教造像", "/sancaiqi/"),
    ("石刻", "/shike/"),
    ("陶器", "/taoqiciqi/"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}


def get(url, retry=2):
    for attempt in range(retry + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.read().decode("utf-8", errors="ignore")
        except Exception as e:
            if attempt == retry:
                raise
            time.sleep(1)
    return ""


ITEM_RE = re.compile(
    r'<a\s+href="([^"]+)"\s+class="item"[^>]*>.*?<span>(.*?)</span>',
    re.S)


def crawl_category(name, path):
    items = []
    page = 1
    while page <= 20:
        url = BASE + path if page == 1 else BASE + path + "p%d.html" % page
        try:
            html = get(url)
        except Exception:
            break
        found = ITEM_RE.findall(html)
        if not found:
            break
        for href, title in found:
            title = re.sub(r"<[^>]+>", "", title).strip()
            full = href if href.startswith("http") else BASE + href
            items.append({"category": name, "name": title, "url": full})
        page += 1
        time.sleep(0.3)
    return items


DESC_RE = re.compile(r'<meta\s+content="([^"]*)"\s+name="description"\s*/?>', re.S)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S)


def parse_detail(html):
    data = {"era": "", "size": "", "provenance": "", "desc": ""}

    m = DESC_RE.search(html)
    if m:
        text = m.group(1).strip()
        era = re.search(r"时代[:：]\s*(.*?)(?=尺寸[:：]|出土|$)", text)
        size = re.search(r"尺寸[:：]\s*(.*?)(?=出土|时代[:：]|$)", text)
        prov = re.search(r"出土时间地点[:：]\s*(.*)$", text)
        if era:
            data["era"] = era.group(1).strip()
        if size:
            data["size"] = size.group(1).strip()
        if prov:
            data["provenance"] = prov.group(1).strip()

    # 正文描述：取明细区域的段落
    body = re.search(r'<div class="detail-content">(.*?)</div>', html, re.S)
    if body:
        text = re.sub(r"<[^>]+>", "\n", body.group(1))
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        data["desc"] = "\n".join(lines)

    return data


def main():
    catalog = []
    for name, path in CATEGORIES:
        items = crawl_category(name, path)
        print("%s：%d 件" % (name, len(items)))
        catalog.extend(items)

    with open(r"D:\毕业设计\build\lymuseum_catalog.json", "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=1)
    print("目录已保存，共 %d 件" % len(catalog))


if __name__ == "__main__":
    main()
