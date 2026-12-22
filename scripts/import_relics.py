# -*- coding: utf-8 -*-
"""
文物数据批量导入工具

用法：
    python import_relics.py <xlsx路径> --out <输出sql> [--reset]

    --reset  先清空 relic / relic_image / relic_color 再导入（用于整体替换）

处理流程：
    1. 读取收集表，按表头名称取列（去掉括号里的说明），列顺序变动不影响；
    2. 校验朝代、文物分类是否在字典内，填错直接报错，不生成 SQL；
    3. 把照片从「文物照片」复制到 backend/uploads；
    4. 调用 extract_colors 提取主色；
    5. 生成 SQL 文件，交给 mysql 客户端执行。
"""
import argparse
import os
import shutil
import sys

import openpyxl

from extract_colors import extract

ROOT = r"D:\毕业设计"
PHOTO_DIR = os.path.join(ROOT, "文物照片")
UPLOAD_DIR = os.path.join(ROOT, "backend", "uploads")

# 朝代字典：与 init-data.sql 中的 id 一致
DYNASTY = {
    "夏": 101, "商": 102, "西周": 103, "春秋": 104, "战国": 105, "秦": 106,
    "汉": 119, "西汉": 107, "东汉": 108, "曹魏": 109, "西晋": 110, "北朝": 120, "北魏": 111,
    "隋": 112, "唐": 113, "宋": 114, "金": 115, "元": 116, "明": 117, "清": 118,
}

# 常见别称 -> 标准写法
DYNASTY_ALIAS = {
    "夏代": "夏", "商代": "商", "秦代": "秦", "隋代": "隋", "唐代": "唐",
    "宋代": "宋", "金代": "金", "元代": "元", "明代": "明", "清代": "清",
}

CATEGORY = {
    "青铜器": 11, "陶器": 12, "瓷器": 20,
    "玉器": 14, "佛教造像": 21, "石刻": 15,
}


def q(value):
    """转成 MySQL 字符串字面量；空值返回 NULL。"""
    if value is None:
        return "NULL"
    text = str(value).strip()
    if text == "":
        return "NULL"
    text = text.replace("\\", "\\\\").replace("'", "\\'")
    return "'" + text + "'"


def parse_level(value):
    """把『国家一级文物』这类写法解析成 1/2/3；无法识别返回 (None, 原值)。"""
    if value is None:
        return None, None
    text = str(value).strip()
    if text == "":
        return None, None
    if text in ("1", "2", "3"):
        return int(text), None
    if "一级" in text:
        return 1, None
    if "二级" in text:
        return 2, None
    if "三级" in text:
        return 3, None
    return None, text


def normalize_header(text):
    """『尺寸(长×宽×高)』-> 『尺寸』；『重量(选填)』-> 『重量』"""
    return str(text).split("(")[0].split("（")[0].strip()


def load_rows(xlsx_path):
    workbook = openpyxl.load_workbook(xlsx_path, data_only=True)
    sheet = workbook.worksheets[0]
    header = [normalize_header(c) for c in next(sheet.iter_rows(min_row=1, max_row=1, values_only=True))]
    rows = []
    for raw in sheet.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip() == "" for v in raw):
            continue
        rows.append(dict(zip(header, raw)))
    return rows, header


def build_sql(rows, reset):
    lines = []
    warnings = []
    errors = []
    summary = []
    color_blocks = []

    lines.append("USE `luoyang_museum`;")
    lines.append("")

    if reset:
        lines.append("-- 清空旧的文物数据")
        lines.append("DELETE FROM `relic_color`;")
        lines.append("DELETE FROM `relic_image`;")
        lines.append("DELETE FROM `relic`;")
        lines.append("")

    lines.append("-- 文物主数据")
    for row in rows:
        sid = int(row.get("序号"))
        name = str(row.get("文物名称") or "").strip()

        # 朝代：优先取「朝代」列，兼容旧表头「年代补充」
        dynasty_raw = str(row.get("朝代") or row.get("年代补充") or "").strip()
        dynasty_name = DYNASTY_ALIAS.get(dynasty_raw, dynasty_raw)

        category_name = str(row.get("文物分类") or "").strip()

        if dynasty_name not in DYNASTY:
            errors.append("[序号 %s %s] 朝代『%s』不在字典内，可选：%s"
                          % (sid, name, dynasty_raw, " / ".join(DYNASTY)))
            continue
        if category_name not in CATEGORY:
            errors.append("[序号 %s %s] 文物分类『%s』不在字典内，可选：%s"
                          % (sid, name, category_name, " / ".join(CATEGORY)))
            continue

        level, bad_level = parse_level(row.get("文物级别"))
        if bad_level:
            warnings.append("[序号 %s %s] 文物级别『%s』无法识别，已按未定级处理"
                            % (sid, name, bad_level))

        photo = str(row.get("封面图片文件名") or "").strip()
        cover_url = ""
        if photo:
            source = os.path.join(PHOTO_DIR, photo)
            if not os.path.exists(source):
                errors.append("[序号 %s %s] 找不到照片：%s" % (sid, name, photo))
            else:
                os.makedirs(UPLOAD_DIR, exist_ok=True)
                shutil.copy2(source, os.path.join(UPLOAD_DIR, photo))
                cover_url = "/uploads/" + photo
                try:
                    for i, c in enumerate(extract(source, 3)):
                        color_blocks.append("(%d, %s, %s, %d),"
                                            % (sid, q(c["hex"]), q(c["name"]), i * 10))
                except Exception as e:
                    warnings.append("[序号 %s %s] 取色失败：%s" % (sid, name, e))
        else:
            warnings.append("[序号 %s %s] 未填写封面图片" % (sid, name))

        weight = row.get("重量")
        if weight:
            weight = str(weight).replace("公斤", "千克")

        values = [
            str(sid),
            q(name),
            q(row.get("文物编号")),
            str(DYNASTY[dynasty_name]),
            str(CATEGORY[category_name]),
            q(row.get("尺寸")),
            q(weight),
            q(row.get("出土地")),
            q(row.get("出土年份")),
            str(level) if level is not None else "NULL",
            q(row.get("现展展厅")),
            q(row.get("一句话简介")),
            q(row.get("详细介绍")),
            q(cover_url),
            "1",
            "1",
            "0",
            str(sid * 10),
        ]
        lines.append(
            "INSERT INTO `relic` (`id`,`name`,`relic_no`,`dynasty_id`,`category_id`,"
            "`size_text`,`weight_text`,`provenance`,`unearthed_year`,"
            "`level`,`hall`,`summary`,`description`,`cover_url`,`status`,`is_featured`,"
            "`view_count`,`sort_no`) VALUES (" + ", ".join(values) + ");")

        summary.append((sid, name, dynasty_name, category_name,
                        level, "有" if weight else "无", photo))

    if color_blocks:
        lines.append("")
        lines.append("-- 文物主色（由照片自动提取）")
        lines.append("INSERT INTO `relic_color` (`relic_id`,`color_hex`,`color_name`,`sort_no`) VALUES")
        lines.append("\n".join(color_blocks).rstrip(",") + ";")

    return "\n".join(lines), warnings, errors, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("xlsx")
    parser.add_argument("--out", required=True, help="输出的 SQL 文件路径")
    parser.add_argument("--reset", action="store_true", help="先清空旧文物数据")
    args = parser.parse_args()

    rows, header = load_rows(args.xlsx)
    print("读取到 %d 行数据" % len(rows))
    print("表头：" + " | ".join(header))
    print()

    sql, warnings, errors, summary = build_sql(rows, args.reset)

    if summary:
        print("%-3s %-22s %-6s %-8s %-5s %-4s %s" % ("序号", "名称", "朝代", "分类", "级别", "重量", "照片"))
        for s in summary:
            print("%-3d %-22s %-6s %-8s %-5s %-4s %s"
                  % (s[0], s[1][:20], s[2], s[3], str(s[4] or "-"), s[5], s[6]))
        print()

    if warnings:
        print("提示：")
        for w in warnings:
            print("  - " + w)
    if errors:
        print("\n错误：")
        for e in errors:
            print("  - " + e)
        print("\n存在错误，未生成 SQL。")
        sys.exit(1)

    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(sql)
    print("\nSQL 已生成：" + args.out)


if __name__ == "__main__":
    main()


