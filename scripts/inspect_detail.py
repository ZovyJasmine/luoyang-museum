# -*- coding: utf-8 -*-
import re
import urllib.request

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

urls = [
    "https://www.lymuseum.cn/taoqiciqi/13372.html",
    "https://www.lymuseum.cn/yuqi/13367.html",
    "https://www.lymuseum.cn/shike/96.html",
]

for url in urls:
    req = urllib.request.Request(url, headers=HEADERS)
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    m = re.search(r'<meta\s+content="([^"]*)"\s+name="description"', html)
    print("URL", url)
    print("  描述meta:", m.group(1) if m else "无")
    b = re.search(r'<div class="detail-content">(.*?)</div>', html, re.S)
    if b:
        t = re.sub(r"<[^>]+>", "\n", b.group(1))
        lines = [x.strip() for x in t.split("\n") if x.strip()]
        print("  正文:", " | ".join(lines)[:300])
    else:
        print("  正文: 未匹配 detail-content")
    print()
