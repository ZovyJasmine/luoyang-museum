# -*- coding: utf-8 -*-
"""生成《毕业设计（论文）开题报告》Word 文档，版式参照学院模板。"""
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

# ============ 需要替换的个人信息 ============
COLLEGE = "计算机学院"
MAJOR_CLASS = "【专业班级】"
TITLE = "基于Spring Boot和Vue 3的\n洛阳博物馆文物展示平台设计与实现"
STUDENT = "×××"
STUDENT_NO = "【学号】"
TEACHERS = "×××"
TEACHER_TITLES = "【职称】"
TEACHER_DEGREES = "【学位】"

SONG = "宋体"
HEI = "黑体"
XINGKAI = "楷体"

CONTENT = [
("h1", "1. 综述本课题国内外研究动态，说明选题的依据和意义"),
("h2", "1.1 国内外研究动态"),
("p", "随着数字技术与文化遗产保护的深度融合，博物馆藏品的数字化展示已成为文博信息化建设的重要方向。其基本做法是借助数字采集、数据库和网络技术，把以实物形态保存的藏品转化为可检索、可浏览、可传播的数字资源，使公众不必到馆也能了解藏品的形制、年代与历史背景。"),
("p", "国内研究动态："),
("p", "国内博物馆数字化建设在近十年明显加速。故宫博物院于2019年上线“数字文物库”，公开十万余件藏品的影像资料，并配套“每日故宫”“全景故宫”等应用，形成了较为完整的线上展示体系；敦煌研究院的“数字敦煌”实现了洞窟的高精度采集与在线浏览；中国国家博物馆、上海博物馆、陕西历史博物馆等也相继推出藏品数据库与线上展览。在技术实现上，国内Web应用普遍采用前后端分离架构，后端以Spring Boot为主，前端以Vue、React为主，接口遵循RESTful风格，结构化信息存放在MySQL等关系型数据库中。"),
("p", "国外研究动态："),
("p", "国外博物馆数字化起步较早。20世纪90年代起，大英博物馆、卢浮宫、纽约大都会艺术博物馆等陆续建立藏品在线数据库，将藏品基本信息与影像向公众开放。2011年谷歌推出Google Arts & Culture平台，以高分辨率影像和虚拟展厅的形式整合了全球数百家机构的藏品资源。在标准层面，国际图像互操作框架（IIIF）为多分辨率影像的发布提供了统一规范，Europeana等项目推动了跨机构元数据的聚合与共享。近年来，三维扫描、摄影测量和WebGL渲染技术逐渐成熟，研究重点从“图文展示”转向“可交互的数字对象”，部分平台已支持藏品的环视与三维查看。在系统实现上，国外较多采用开源内容管理系统或微服务架构，强调元数据规范与长期保存。"),
("p", "总体来看，藏品数字化展示在标准规范、影像采集和平台建设方面已有较多成果，但机构之间并不均衡。国家级、省级大馆资源充足，而大量市级博物馆仍以官网栏目形式发布少量“精选藏品”，信息维度单一，缺少分类检索与关联推荐。以洛阳博物馆为例，其官网“典藏精选”按青铜器、陶器、瓷器、玉器、佛教造像、石刻六类组织，但每件藏品仅提供名称、时代、尺寸、出土时间地点和一张图片，尚不支持多条件筛选和关键词检索。中小博物馆缺少成本可控、易于维护、面向公众的展示方案，这正是本课题希望补充的部分。"),
("h2", "1.2 选题的依据和意义"),
("p", "选题依据："),
("p", "（1）政策与行业需求。国家持续推进文物数字化保护与利用，“让文物活起来”已成为文博行业的普遍要求，博物馆线上服务能力成为评价其公共文化服务水平的重要方面。"),
("p", "（2）现实需求明确。洛阳博物馆藏品体系完整、地域特色鲜明，但线上公开的信息有限，观众在参观前后缺少便捷的检索与了解渠道。"),
("p", "（3）技术条件成熟。Spring Boot与Vue 3生态完善、社区资料丰富，开发周期短，适合在毕业设计的时间范围内完成一个可运行、可演示的完整系统。"),
("p", "（4）数据来源可行。博物馆官网公开的藏品资料足以支撑数十件规模的展示平台，不涉及内部管理数据和敏感信息。"),
("p", "选题意义："),
("p", "（1）提升藏品信息的可及性。把分散在网页栏目中的藏品信息结构化，提供分类浏览、条件筛选和关键词检索，降低公众获取信息的成本。"),
("p", "（2）提供可复制的建设方案。系统基于开源技术栈构建，部署成本低，对同类中小博物馆具有参考价值。"),
("p", "（3）体现地域文化特色。以洛阳出土文物为主体，突出青铜礼器、唐三彩等地域文化符号，使平台具有辨识度。"),
("p", "（4）锻炼工程实践能力。完整经历需求分析、数据库设计、接口开发、前端实现、系统测试与部署的全过程，把课程中学到的知识串成一条完整的工程链路。"),
("h1", "2. 研究的基本内容，拟解决的主要问题"),
("h2", "2.1 研究的基本内容"),
("p", "（1）需求分析与数据模型设计。梳理公众浏览藏品的典型路径，确定“分类浏览—筛选检索—查看详情”的主线，并据此设计分类字典、文物信息、文物图片、文物主色和后台管理员五张数据表。"),
("p", "（2）后端服务开发。基于Spring Boot 3和MyBatis-Plus实现文物列表、详情、相关推荐、每日一物、分类查询等接口，统一返回结构和异常处理，并使用分页插件完成数据分页。"),
("p", "（3）后台管理功能。实现管理员登录、文物信息增删改查、上下架管理、分类维护和图片上传，使平台具备持续维护数据的能力。"),
("p", "（4）前端页面开发。基于Vue 3和Element Plus实现首页、文物库、文物详情和搜索页面，采用响应式布局适配电脑与手机浏览器，同时实现后台管理界面。"),
("p", "（5）文物数据采集与整理。依据博物馆官网公开资料整理文物名称、年代、尺寸、出土地等信息，统一编号规则，并完成图片的收集、命名与入库。"),
("p", "（6）系统测试与部署。对接口和页面进行功能测试，验证筛选、检索、上传等关键路径，并完成局域网环境下的部署与多终端访问验证。"),
("h2", "2.2 拟解决的主要问题"),
("p", "（1）藏品信息的结构化组织。官网以栏目形式发布藏品，字段不统一。需要抽象出稳定的字段集合，并把朝代、文物分类等维度拆成可复用的分类字典，避免后期扩充时反复改表。"),
("p", "（2）多条件检索与结果排序。观众往往按朝代或文物分类浏览，也可能直接搜索名称。需要在数据库层面完成联表查询与条件拼接，并保证分页和排序的正确性。"),
("p", "（3）图片资源的管理与访问。文物图片数量多、命名不统一，需要设计统一的上传与存储规则，处理中文文件名和访问路径，避免图片无法显示。"),
("p", "（4）后台接口的安全控制。管理接口面向公网时存在被恶意调用的风险，需要通过令牌鉴权、密码加密存储和上传文件类型校验等手段加以约束。"),
("p", "（5）多终端适配。观众使用手机访问的比例较高，需要在同一套页面中兼顾电脑与手机的排版差异。"),
("h1", "3. 研究步骤、方法及措施"),
("h2", "3.1 研究步骤"),
("p", "（1）资料收集与需求分析。查阅博物馆数字化相关文献与同类平台，明确功能边界，形成需求清单。"),
("p", "（2）技术选型与环境搭建。确定Spring Boot 3、MyBatis-Plus、MySQL 8、Vue 3的技术组合，搭建开发环境与版本管理。"),
("p", "（3）数据库设计与建表。完成五张数据表的结构设计，编写建表脚本与初始化数据，并制定增量修改脚本。"),
("p", "（4）后端接口开发。按“统一返回—分页—业务接口—后台接口”的顺序推进，使用接口文档工具边开发边调试。"),
("p", "（5）前端页面开发。先完成展示端三个核心页面，再实现后台管理页面，逐步与接口联调。"),
("p", "（6）测试、部署与文档撰写。开展功能测试与兼容性测试，完成部署验证，整理接口文档与使用说明，撰写毕业论文。"),
("h2", "3.2 方法和措施"),
("p", "本研究以工程实践为主，综合采用文献研究法、原型法和实验法。通过文献研究了解同类平台的功能构成与技术路线；通过原型法先搭出页面骨架和接口契约，再逐步填充实现；通过实验法对筛选、检索、上传等功能逐项验证，记录问题并迭代修改。技术上采用分层架构（控制层、业务层、数据访问层）保证代码可维护，使用统一返回结构和全局异常处理降低前后端联调成本，使用令牌鉴权保护后台接口，并通过脚本批量导入文物数据，减少重复录入。"),
("h1", "4. 研究工作进度"),
("p", "第1-2周：收集并分析博物馆数字化相关资料，明确功能需求，完成技术选型与开发环境搭建。"),
("p", "第3-4周：完成数据库设计，建立文物、分类、图片、主色和管理员五张数据表，搭建后端项目骨架。"),
("p", "第5-6周：实现文物列表、详情、检索、相关推荐等公开接口，完成统一返回、异常处理与接口文档。"),
("p", "第7-8周：实现后台登录、文物增删改查、分类维护与图片上传，完成展示端页面与接口联调。"),
("p", "第9周：完成系统测试与性能优化，进行局域网部署和多终端访问验证。"),
("p", "第10周：撰写毕业设计论文，整理文档资料，准备答辩。"),
("h1pb", "5. 主要参考文献"),
("ref", "[1] 王珊, 萨师煊. 数据库系统概论[M]. 5版. 北京: 高等教育出版社, 2014."),
("ref", "[2] 张海藩, 牟永敏. 软件工程导论[M]. 6版. 北京: 清华大学出版社, 2013."),
("ref", "[3] Craig Walls. Spring实战[M]. 6版. 张卫滨, 译. 北京: 人民邮电出版社, 2022."),
("ref", "[4] 梁灏. Vue.js实战[M]. 北京: 清华大学出版社, 2017."),
("ref", "[5] 李刚. 轻量级Java EE企业应用实战[M]. 6版. 北京: 电子工业出版社, 2020."),
("ref", "[6] Fielding R T. Architectural Styles and the Design of Network-based Software Architectures[D]. Irvine: University of California, 2000."),
("ref", "[7] 全国信息技术标准化技术委员会. 计算机软件文档编制规范: GB/T 8567-2006[S]. 北京: 中国标准出版社, 2006."),
("ref", "[8] 国家质量监督检验检疫总局, 中国国家标准化管理委员会. 信息与文献 参考文献著录规则: GB/T 7714-2015[S]. 北京: 中国标准出版社, 2015."),
("ref", "[9] Spring. Spring Boot Reference Documentation[EB/OL]. https://docs.spring.io/spring-boot/docs/current/reference/html/, 2026-10-01."),
("ref", "[10] Vue.js. Vue 3 官方文档[EB/OL]. https://cn.vuejs.org/guide/, 2026-10-01."),
("h1", "6. 答辩内容"),
("p", "（1）该课题有什么意义？"),
("p", "该课题把博物馆公开的藏品资料整理成结构化的展示平台，解决地方博物馆线上信息零散、检索不便的问题。对公众而言，参观前后都能方便地查询文物信息；对博物馆而言，提供了一套成本较低、可自行维护的线上展示方案；对我个人而言，完整走了一遍从需求分析到部署上线的开发流程。"),
("p", "（2）为什么选择前后端分离架构？"),
("p", "前后端分离后，后端只负责提供JSON接口，前端只负责渲染页面，两者可以独立开发和调试。这样做的直接好处是：以后开发微信小程序时，可以直接复用同一套接口，不需要重写后端；同时也便于把展示端和后台管理拆成不同的页面入口。"),
("p", "（3）文物数据从哪里来，如何保证准确性？"),
("p", "数据主要来自洛阳博物馆官网“典藏精选”栏目公开的名称、时代、尺寸、出土时间地点等信息，并记录每件文物的资料来源以便核对。馆藏编号未对外公开，因此采用平台编号（LYB-0001形式）作为系统内的唯一标识，仅用于管理，不代表馆藏实际编号。"),
("p", "（4）文物的分类为什么按朝代和文物分类两个维度设计？"),
("p", "观众浏览藏品时，最常见的两种诉求是“想看某个时期的文物”和“想看某一类文物”。朝代与文物分类互相独立，组合起来即可覆盖大部分浏览场景。实现上把两个维度放在同一张分类字典表中，用类型字段区分，这样以后增加展厅、工艺等维度时不必新建表。"),
("p", "（5）后台管理如何保证安全？"),
("p", "后台接口统一经过令牌校验，未登录或令牌过期都会被拒绝；管理员密码使用BCrypt加密存储，数据库泄露也无法还原明文；上传接口限制文件类型和大小，并对文件名重新生成，避免路径穿越；删除分类前会检查是否仍有文物引用，防止出现无效关联。"),
]


def set_font(run, name, size, bold=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), name)


def add_para(container, text, kind):
    # h1pb：在表格单元格内显式插入分页符（段前分页属性在单元格里不生效）
    if kind == "h1pb":
        brk = container.add_paragraph()
        brk.paragraph_format.space_before = Pt(0)
        brk.paragraph_format.space_after = Pt(0)
        brk.paragraph_format.line_spacing = 1.0
        brk.add_run().add_break(WD_BREAK.PAGE)

    p = container.add_paragraph()
    pf = p.paragraph_format

    if kind in ("h1", "h1pb"):
        pf.first_line_indent = Pt(0)
        pf.space_before = Pt(6)
        pf.space_after = Pt(2)
        pf.line_spacing = 1.0
        # 标题不能落在页面最后一行，必须跟下一段在一起
        pf.keep_with_next = True

        run = p.add_run(text)
        set_font(run, SONG, 12, bold=True)
    elif kind == "h2":
        pf.first_line_indent = Pt(24)
        pf.space_before = Pt(3)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.keep_with_next = True
        run = p.add_run(text)
        set_font(run, SONG, 12, bold=True)
    elif kind == "ref":
        pf.first_line_indent = Pt(0)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        run = p.add_run(text)
        set_font(run, SONG, 12)
    else:
        pf.first_line_indent = Pt(24)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        # 答辩问题行不能和答案分到两页
        if text.startswith("（") and text.rstrip().endswith("？") and len(text) < 40:
            pf.keep_with_next = True
        run = p.add_run(text)
        set_font(run, SONG, 12)
    return p


def set_cell_text(cell, text, bold=False, size=12, align="center"):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if align == "center" else WD_ALIGN_PARAGRAPH.LEFT
    pieces = str(text).split("\n")
    run = p.add_run(pieces[0])
    set_font(run, SONG, size, bold=bold)
    for piece in pieces[1:]:
        run.add_break()
        run = p.add_run(piece)
        set_font(run, SONG, size, bold=bold)


def set_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)


def set_row_height(row, cm):
    trPr = row._tr.get_or_add_trPr()
    trHeight = OxmlElement("w:trHeight")
    trHeight.set(qn("w:val"), str(int(cm * 567)))
    trHeight.set(qn("w:hRule"), "atLeast")
    trPr.append(trHeight)


def main(out_path):
    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(3.0)

    normal = doc.styles["Normal"]
    normal.font.name = SONG
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    # 校名
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("洛阳理工学院")
    set_font(r, XINGKAI, 22, bold=True)

    # 文档标题
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("毕业设计（论文）开题报告")
    set_font(r, HEI, 18, bold=True)

    # 院部与班级
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("院（部）：" + COLLEGE)
    set_font(r, SONG, 10.5)
    r = p.add_run("       专业班级：" + MAJOR_CLASS)
    set_font(r, SONG, 10.5)

    table = doc.add_table(rows=7, cols=6)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    widths = [2.12, 3.70, 1.77, 3.22, 1.37, 2.85]
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Cm(widths[idx])

    # 第 1 行：课题名称
    set_cell_text(table.cell(0, 0), "课题名称", bold=True)
    m = table.cell(0, 1).merge(table.cell(0, 5))
    set_cell_text(m, TITLE)
    set_row_height(table.rows[0], 1.02)

    # 第 2 行：姓名 / 学号
    set_cell_text(table.cell(1, 0), "学生姓名", bold=True)
    set_cell_text(table.cell(1, 1), STUDENT)
    set_cell_text(table.cell(1, 2), "学号", bold=True)
    m = table.cell(1, 3).merge(table.cell(1, 5))
    set_cell_text(m, STUDENT_NO)
    set_row_height(table.rows[1], 1.02)

    # 第 3 行：指导教师 / 职称 / 学位
    set_cell_text(table.cell(2, 0), "指导教师", bold=True)
    set_cell_text(table.cell(2, 1), TEACHERS)
    set_cell_text(table.cell(2, 2), "职称", bold=True)
    set_cell_text(table.cell(2, 3), TEACHER_TITLES)
    set_cell_text(table.cell(2, 4), "学位", bold=True)
    set_cell_text(table.cell(2, 5), TEACHER_DEGREES)
    set_row_height(table.rows[2], 1.33)

    # 第 4 行：课题来源 / 课题类型
    set_cell_text(table.cell(3, 0), "课题来源", bold=True)
    m = table.cell(3, 1).merge(table.cell(3, 2))
    set_cell_text(m, "实验、实习、工程实践和社会调查等社会实践☑\n其他☐", size=11, align="left")
    set_cell_text(table.cell(3, 3), "课题类型", bold=True)
    m = table.cell(3, 4).merge(table.cell(3, 5))
    set_cell_text(m, "毕业设计 ☑\n毕业论文 ☐", align="left")
    set_row_height(table.rows[3], 2.02)

    # 第 5 行：正文
    body = table.cell(4, 0).merge(table.cell(4, 5))
    body.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    first = body.paragraphs[0]
    first.paragraph_format.space_before = Pt(2)
    first.paragraph_format.space_after = Pt(0)
    first.paragraph_format.line_spacing = 1.0
    first.paragraph_format.first_line_indent = Pt(0)
    # 复用第一段承载第一条内容
    kind, text = CONTENT[0]
    run = first.add_run(text)
    set_font(run, SONG, 12, bold=True)
    for kind, text in CONTENT[1:]:
        add_para(body, text, kind)

    # 第 6 行：指导教师意见
    row6 = table.cell(5, 0).merge(table.cell(5, 5))
    row6.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    p = row6.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("7. 指导教师意见")
    set_font(r, SONG, 12, bold=True)

    p = row6.add_paragraph()
    p.paragraph_format.space_before = Pt(54)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("指导教师签字：                    ")
    set_font(r, SONG, 10.5)

    p = row6.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("年     月     日          ")
    set_font(r, SONG, 10.5)

    # 第 7 行：专业负责人意见
    row7 = table.cell(6, 0).merge(table.cell(6, 5))
    row7.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    p = row7.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("8. 专业负责人意见")
    set_font(r, SONG, 12, bold=True)

    p = row7.add_paragraph()
    p.paragraph_format.space_before = Pt(42)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("专业负责人签字：                  ")
    set_font(r, SONG, 10.5)

    p = row7.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("年     月     日          ")
    set_font(r, SONG, 10.5)

    doc.save(out_path)
    print("已生成：" + out_path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else r"D:\毕业设计\开题报告.docx")







