# 洛阳博物馆文物展示平台

基于 Spring Boot 3 + Vue 3 的馆藏文物展示系统，包含文物图谱、语音导览、出土地图与拍照识别四个模块。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Java 21、Spring Boot 3.3、MyBatis-Plus 3.5、MySQL 8、JWT |
| 前端 | Vue 3、Vite 6、Element Plus、vue-router、axios |
| 地图 | 高德地图 JS API 2.0 |
| 语音 | edge-tts（微软语音合成，预生成 mp3） |
| 识别 | ONNX Runtime + CLIP ViT-B/32 视觉特征比对 |
| 智能体 | Ollama + Qwen3-4B（本地部署，意图识别 + 讲解生成） |
| 检索增强 | bge-small-zh-v1.5（ONNX，512 维）+ 余弦相似度语义检索 |

## 目录结构

```
D:\毕业设计
├── backend/            Spring Boot 后端（含数据库脚本）
│   ├── src/main/resources/db/    建表与增量脚本
│   └── uploads/                  图片与语音文件
├── frontend/           Vue 3 前端
├── ai-service/         拍照识别服务（Python Flask）
├── 文物照片/            63 件文物原图
├── 文物资料收集表.xlsx   文物原始资料
└── build/models/       CLIP 模型与特征库
```

## 启动方式（推荐：双击启动脚本）

项目根目录下的 **`启动全部.bat`**，双击即可：

- 自动启动后端（8080，已内置前端页面）
- 自动启动拍照识别服务（8081）
- 15 秒后自动打开浏览器

## 手动启动（两个服务）

前端已打包进 Spring Boot 的 `static` 目录，**不需要再单独启动 Vite**。

### 后端（8080，含前台页面）

```bash
cd D:\毕业设计\backend
java -jar target/museum-1.0.0.jar
```

或在 IDEA 里运行 `MuseumApplication`。

依赖 MySQL：库名为 `luoyang_museum`，账号与密码在本机的 `backend/src/main/resources/application-local.yml` 中配置。

### 识别与智能体服务（8081）

> 智能体还需要本机 Ollama（安装后默认开机自启）。模型目录已设到 `D:\毕业设计\build\ollama-models`。

```bash
cd D:\毕业设计\ai-service
set PYTHONPATH=D:\毕业设计\.pylibs
D:\Anaconda\python.exe -X utf8 app.py
```

不启动也能正常浏览网站，只有拍照识别会提示"识别服务未启动"。

### 前端开发模式（改代码时用）

```bash
cd D:\毕业设计\frontend
npm run dev
```

开发服务器 5173 会把 `/api` 和 `/uploads` 代理到 8080。
首次克隆后，在 `frontend` 目录执行 `npm ci` 安装依赖。地图功能需要在本机新建 `frontend/.env.local`，配置 `VITE_AMAP_KEY` 和 `VITE_AMAP_SECURITY_CODE`。本地配置文件由 Git 自动忽略。

改完前端要重新打包进后端：

```bash
cd D:\毕业设计\frontend
npm run build
```

然后把 `frontend/dist` 下的内容复制到 `backend/src/main/resources/static/`，重新 `mvn package`。

## 访问地址

| 页面 | 地址 |
|---|---|
| 前台首页 | http://localhost:8080 |
| 文物图谱 | http://localhost:8080/relics |
| 出土地图 | http://localhost:8080/map |
| 拍照识别 | http://localhost:8080/recognize |
| 后台登录 | http://localhost:8080/admin/login |

后台初始管理员账号与密码以本机的 `application-local.yml` 配置为准。

## 功能说明

**文物图谱**：按朝代、分类筛选，支持关键词搜索与排序，详情页含尺寸、出土地、主色、相关推荐。

**语音导览**：63 件文物的详细介绍已合成为女声 mp3（约 25–35 秒），详情页可直接播放。

**出土地图**：42 处出土地在高德地图上聚合展示，点标记看该地出土文物；左侧列表可搜索，文物详情页可一键跳转到对应地点。

**拍照识别**：上传或摄像头拍照，CLIP 视觉特征与 63 件馆藏比对，返回相似度前 5 名。同源图片变换测试 Top1 100%，真实拍摄受光照角度影响，实际准确率约 60–80%。

**智能体导览**：右下角「问」按钮打开对话窗。用户自然语言提问，Qwen3-4B 先把问题解析成检索条件，后端据此查库，再由模型组织成讲解口吻回答，并附上相关文物卡片。

**RAG 检索**：63 件文物的「名称 + 朝代 + 分类 + 出土地 + 简介 + 详情」用 bge-small-zh-v1.5 编码成 512 维向量建索引。提问分三路处理——结构化条件（朝代/分类/关键词）走 SQL 查询，主题类问题（如「和丝绸之路有关的」「造型奇特的」）走向量检索，结构化命中不足 3 条时自动用语义结果补齐，属于混合召回。

架构上是「模型只做理解和表达，查询由后端执行」，避免小模型自由发挥导致幻觉。实测 16 个问题的意图识别准确率 94%，平均 3 秒，完整问答 6–13 秒。

## 数据库脚本

按顺序执行 `backend/src/main/resources/db/` 下的脚本：

```
schema.sql                 建表
init-data.sql              初始分类与管理员
migration-02 ~ 08          历次结构调整
migration-09-relic-site.sql 出土地表
```

## 数据规模

- 文物 63 件（青铜器 10、陶器 20、瓷器 3、玉器 19、佛教造像 4、石刻 7）
- 朝代 20 项（夏至清）
- 出土地 42 处
- 语音 63 条
- 图片 63 张

## 说明

数据来源为洛阳博物馆官网「典藏精选」栏目，本项目为毕业设计作品，非官方站点。
