# -*- coding: utf-8 -*-
import shutil, os
from docx import Document

SRC = r"C:\Users\Administrator\Desktop\周科研.docx"
DST = r"C:\Users\Administrator\Desktop\周科研-简历-20261126.docx"
shutil.copy2(SRC, DST)

TECH = ("技术栈：Java 21、Spring Boot 3.3、MyBatis-Plus 3.5、MySQL 8、JWT、SpringDoc、"
        "Vue 3、Vite 6、Element Plus、Axios、高德地图 JS API 2.0、ONNX Runtime、"
        "CLIP（ViT-B/32）、bge-small-zh-v1.5、Ollama（Qwen3-4B）、Flask、edge-tts。")

INTRO = ("项目简介：面向洛阳博物馆 63 件馆藏文物的展示平台，覆盖「浏览 → 讲解 → 定位 → 识别 → 问答」"
         "完整闭环：文物图谱与多维筛选、语音导览、出土地图聚合、拍照识别、基于 RAG 的本地大模型"
         "导览助手，配套后台内容管理；前端构建产物打包进 Spring Boot，单端口部署。")

D1 = ("1、基于 Spring Boot 3 + MyBatis-Plus + MySQL 8 搭建后端，统一封装 Result 返回体、全局异常、"
      "逻辑删除、JWT 鉴权与上传白名单；设计文物、分类字典、图片、主色、出土地、会话消息共 8 张表，"
      "用 type 字段把「朝代」与「文物分类」收敛进同一张字典表，以 10 个可重复执行的增量脚本管理"
      "结构演进，保证字典与表结构变更可回溯、可重放，避免朝代与分类两套枚举分散维护。")

D2 = ("2、从洛阳博物馆官网「典藏精选」采集 6 个栏目 66 条记录，按名称匹配出 63 件文物，解析详情页 "
      "meta 提取时代、尺寸、出土信息并回填资料表；清洗并统一 63 张藏品图的格式与编码；再用高德"
      "地理编码 + POI 检索把 49 种出土地写法归并为 42 个地点，对 6 处歧义位置人工校准，并标注 "
      "exact / village / approx 三级位置精度。")

D3 = ("3、基于 ONNX Runtime 部署 CLIP ViT-B/32 视觉编码器（335 MB），为 63 件文物建立 512 维特征库，"
      "实现上传与摄像头拍照的 Top5 相似检索；对旋转、裁剪、调光、模糊、噪声 6 类变换共 378 次测试，"
      "Top1 命中 100%；考虑到余弦相似度并非概率，展示层只保留排序与候选图，不输出百分比。")

D4 = ("4、本地部署 Ollama + Qwen3-4B 构建导览智能体，并接入 RAG：先用 JSON Schema 约束模型输出"
      "意图与检索条件，再按意图三路召回——朝代 / 分类走 SQL、主题描述用 bge-small-zh-v1.5 编码的 "
      "512 维向量做语义检索、结构化命中不足 3 条时用语义结果补齐；回答阶段由模型基于召回资料组织"
      "讲解，避免编造。16 个问题意图识别准确率 94%、平均 3 秒；用 Flask → Java SseEmitter → 前端 "
      "EventSource 打通 SSE 流式输出，首字节 2.9 秒。")

d = Document(DST)
cell = d.tables[0].rows[2].cells[0]
paras = cell.paragraphs

idx_museum = next(i for i, p in enumerate(paras) if p.text.strip().startswith("2026.10"))
idx_news = next(i for i, p in enumerate(paras) if p.text.strip().startswith("2026.09"))
print("博物馆段落", idx_museum, "新闻段落", idx_news)

def set_text(p, text):
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ""
    else:
        p.add_run(text)

set_text(paras[idx_museum + 1], TECH)
set_text(paras[idx_museum + 2], INTRO)
set_text(paras[idx_museum + 4], D1)
set_text(paras[idx_museum + 5], D2)
set_text(paras[idx_museum + 6], D3)
set_text(paras[idx_museum + 7], D4)

# 原来第 5 条（idx+8）删掉
drop = paras[idx_museum + 8]
if drop.text.strip().startswith("5、"):
    drop._element.getparent().remove(drop._element)
    print("已删除原第 5 条")

d.save(DST)
print("已保存:", DST)