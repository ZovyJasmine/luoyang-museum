# -*- coding: utf-8 -*-
"""生成《毕业设计（论文）任务书》Word 文档，版式参照学院任务书模板。"""
import sys

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SONG = "宋体"

TITLE = ["基于Spring Boot和Vue 3的", "洛阳博物馆文物展示平台设计与实现"]

GOAL = [
    "文物是承载历史文化的重要载体，如何把馆藏信息以清晰、可检索的方式呈现给公众，是博物馆数字化建设的重要任务。目前多数市级博物馆仍以官网栏目形式发布少量精选藏品，每件只提供名称、时代、尺寸和一张图片，信息维度单一，缺少分类筛选与关键词检索，公众在参观前后难以快速了解文物背景。因此，设计并实现一个面向公众的文物展示平台，对提升藏品信息的可及性、推动地方文化传播具有现实意义。",
    "系统能够实现以下功能：",
    "（1）文物分类浏览，按朝代与文物分类两个维度组织藏品；",
    "（2）文物列表的多条件筛选与关键词检索，支持分页展示；",
    "（3）文物详情展示，包括图片、尺寸、出土地、文物级别、主色色板与相关推荐；",
    "（4）后台管理功能，支持管理员登录、文物信息增删改查、图片上传与上下架；",
    "（5）响应式页面设计，兼容电脑与手机浏览器访问。",
]

REQUIRE = [
    "（毕业设计说明书图纸规格、张数，说明书页数等；毕业论文说明论文字数等）",
    "利用Java语言、Spring Boot框架、MySQL数据库与Vue 3前端框架等知识和技术，开发一个洛阳博物馆文物展示平台。要求：",
    "1. 实现主要内容中规定的功能，且前后端程序能够正确运行；",
    "2. 接口遵循RESTful规范，返回结构统一，具备统一的异常处理；",
    "3. 后台接口须登录鉴权，管理员密码加密存储，上传文件做类型与大小限制；",
    "4. 完成不少于20件文物的数据采集与录入，文字信息准确、图片来源可查；",
    "5. 按照《洛阳理工学院毕业设计（论文）管理规定》完成一份符合学校统一格式要求的毕业论文，描述毕业设计成果的设计思想和实现过程，字数不少于0.8万字。",
]

SCHEDULE = [
    "第1周：收集博物馆数字化相关文献与同类平台资料，明确研究内容和任务",
    "第2-3周：完成需求分析，确定技术方案，搭建开发环境",
    "第4周：设计数据库结构，收集并整理文物数据与图片",
    "第5-9周：编写后端接口与前端页面，完成系统联调与测试",
    "第10周：整理资料，撰写论文，制作PPT，准备答辩",
]


def set_font(run, name, size, bold=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), name)


def fill_cell(cell, paragraphs, indent=True, middle=False):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER if middle else WD_ALIGN_VERTICAL.TOP
    first = True
    for text in paragraphs:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.05
        pf.first_line_indent = Pt(24) if indent else Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(text)
        set_font(run, SONG, 12)


def set_borders(table, sz="8"):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)


def set_cell_margins(table, left=0.15, right=0.15, top=0.08, bottom=0.08):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement("w:" + side)
        el.set(qn("w:w"), str(int(val * 567)))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def set_row_height(row, cm):
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(int(cm * 567)))
    h.set(qn("w:hRule"), "atLeast")
    trPr.append(h)


def main(out_path):
    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.6)
    section.right_margin = Cm(2.6)

    normal = doc.styles["Normal"]
    normal.font.name = SONG
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    table = doc.add_table(rows=4, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_borders(table, "8")
    set_cell_margins(table)

    # 必须同时设置 tblLayout=fixed 和 gridCol 宽度，否则 Word 会把两列按内容均分
    widths = [3.3, 12.5]
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    table._tbl.tblPr.append(layout)
    for idx, w in enumerate(widths):
        table.columns[idx].width = Cm(w)
    for row in table.rows:
        for idx, w in enumerate(widths):
            row.cells[idx].width = Cm(w)

    # 第 1 行：课题名称
    fill_cell(table.cell(0, 0), ["课题名称"], indent=False, middle=True)
    fill_cell(table.cell(0, 1), TITLE, indent=False, middle=True)
    set_row_height(table.rows[0], 0.95)

    # 第 2 行：主要研究目标
    fill_cell(table.cell(1, 0), ["主要研究目标", "（或研究内容）"], indent=False)
    fill_cell(table.cell(1, 1), GOAL)

    # 第 3 行：课题要求
    fill_cell(table.cell(2, 0), ["课题要求、主要", "任务及数量"], indent=False)
    fill_cell(table.cell(2, 1), REQUIRE)

    # 第 4 行：进度计划
    fill_cell(table.cell(3, 0), ["进度计划"], indent=False)
    fill_cell(table.cell(3, 1), SCHEDULE)

    doc.save(out_path)
    print("已生成：" + out_path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else r"D:\毕业设计\任务书.docx")





