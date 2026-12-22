# -*- coding: utf-8 -*-
"""
文物主色提取工具

用法：
    python extract_colors.py <图片目录> [--top 3]

输出：
    每张图片一行 JSON，包含按占比排序的主色（色值 + 中文色名 + 占比）。

设计思路：
    1. 缩放到 300px，速度优先，取色不需要原图分辨率；
    2. 用 HSV 过滤掉"低饱和度的灰色/白色背景"——影棚灰底饱和度很低，
       文物本身（青铜绿、陶褐）饱和度明显更高，这个阈值能干净地分开；
    3. 对剩下的像素做中位切分量化，取出现次数最多的 N 个颜色；
    4. 把 RGB 距离过近的颜色合并，避免出现"三种差不多的绿"。
"""
import argparse
import colorsys
import json
import os
import sys

from PIL import Image

# 合并阈值：两个颜色的 RGB 欧氏距离小于这个值就认为是一种颜色
MERGE_DISTANCE = 35


def rgb_to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def color_name(rgb):
    """根据色相/饱和度/明度给出一个中文色名，够用即可。"""
    r, g, b = [v / 255 for v in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    hue = h * 360

    if s < 0.12:
        prefix = "深" if v < 0.3 else ("浅" if v > 0.8 else "")
        return prefix + "灰"

    if hue < 15 or hue >= 345:
        base = "红褐" if v < 0.55 else "朱红"
    elif hue < 40:
        base = "褐" if v < 0.5 else "橙"
    elif hue < 65:
        base = "土黄" if s < 0.45 else "黄"
    elif hue < 100:
        base = "黄绿"
    elif hue < 160:
        base = "青绿" if v < 0.6 else "绿"
    elif hue < 200:
        base = "青"
    elif hue < 250:
        base = "蓝"
    elif hue < 290:
        base = "紫"
    else:
        base = "紫红"

    if v < 0.35:
        return "深" + base
    if v > 0.85 and s < 0.3:
        return "浅" + base
    return base


def distance(c1, c2):
    return sum((a - b) ** 2 for a, b in zip(c1, c2)) ** 0.5


def background_colors(image, clusters=4):
    """
    取图片四边一圈像素，聚类成若干个背景色。
    为什么要多个：影棚图常见"上方淡蓝、下方白"的渐变，
    只取一个中位数会让其中一半背景漏过去，最终把背景当成文物主色。
    """
    w, h = image.size
    band = max(3, min(w, h) // 20)
    pixels = []
    for y in range(h):
        for x in range(w):
            if x < band or x >= w - band or y < band or y >= h - band:
                pixels.append(image.getpixel((x, y)))

    canvas = Image.new("RGB", (len(pixels), 1))
    canvas.putdata(pixels)
    quantized = canvas.quantize(colors=clusters, method=Image.MEDIANCUT)
    palette = quantized.getpalette()
    return [tuple(palette[i * 3: i * 3 + 3]) for _, i in quantized.getcolors()]


def extract(path, top_n=3):
    image = Image.open(path).convert("RGB")
    image.thumbnail((300, 300))

    bg_colors = background_colors(image)
    kept = []
    for (r, g, b) in image.getdata():
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        # 1) 排除接近背景色的像素（灰底、白底、淡蓝底都能覆盖）
        if min(distance((r, g, b), c) for c in bg_colors) < 55:
            continue
        # 2) 排除低饱和的灰白像素
        if s < 0.15:
            continue
        # 3) 排除近乎全黑/全白的极端值
        if v < 0.10 or v > 0.98:
            continue
        kept.append((r, g, b))

    # 主体占比过小时（如浅色玉器与浅色背景接近），退回"中心裁切"策略
    if len(kept) < 300:
        w, h = image.size
        box = (int(w * 0.18), int(h * 0.18), int(w * 0.82), int(h * 0.82))
        center = image.crop(box)
        kept = [p for p in center.getdata()]

    canvas = Image.new("RGB", (len(kept), 1))
    canvas.putdata(kept)
    quantized = canvas.quantize(colors=max(top_n * 2, 6), method=Image.MEDIANCUT)
    palette = quantized.getpalette()
    counts = sorted(quantized.getcolors(), reverse=True)

    merged = []
    for count, index in counts:
        rgb = tuple(palette[index * 3: index * 3 + 3])
        if any(distance(rgb, m["rgb"]) < MERGE_DISTANCE for m in merged):
            continue
        merged.append({"rgb": rgb, "count": count})
        if len(merged) >= top_n:
            break

    total = sum(m["count"] for m in merged) or 1
    return [
        {
            "hex": rgb_to_hex(m["rgb"]),
            "name": color_name(m["rgb"]),
            "weight": round(m["count"] / total, 2),
        }
        for m in merged
    ]

def main():
    parser = argparse.ArgumentParser(description="提取文物图片主色")
    parser.add_argument("directory", help="图片所在目录")
    parser.add_argument("--top", type=int, default=3, help="每张图取几个主色，默认 3")
    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print("目录不存在：" + args.directory)
        sys.exit(1)

    exts = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
    files = sorted(f for f in os.listdir(args.directory) if f.lower().endswith(exts))
    if not files:
        print("目录下没有图片")
        return

    for name in files:
        path = os.path.join(args.directory, name)
        try:
            colors = extract(path, args.top)
        except Exception as e:
            print(json.dumps({"file": name, "error": str(e)}, ensure_ascii=False))
            continue
        print(json.dumps({"file": name, "colors": colors}, ensure_ascii=False))


if __name__ == "__main__":
    main()


