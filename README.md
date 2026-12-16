# k-system

`k short for knowledge` — 一站式、多学科、AI 深度驱动的知识体系平台。

- **在线演示（GitHub Pages · 数学 311 知识点 + 电子工程统一主线）**：https://cautonwong.github.io/k-system/
- **项目看板（GitHub Projects）**：https://github.com/users/cautonwong/projects/7
- **云端 Manim 渲染工作流**：https://github.com/cautonwong/k-system/actions/workflows/manim-render.yml
- **架构与流水线说明**：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 快速启动（Docker 局域网部署）

```bash
cp .env.example .env
docker compose up -d --build
```

启动后局域网内任意设备访问 `http://<宿主机IP>:8080`：
- `/`：多学科知识体系交互图谱（顶部支持多学科切换；阶段 1 内置数学 311 知识点全景演绎图、公理生长树、因果聚焦图、公理目录表 + 3,510 真题 + 161 节 Manim 视频 + Livebook 互动实验室 + `/阿基米德` AI 对话）
- `/docs`：FastAPI 自动交互 API 文档（`/api/subjects`、`/api/exams/export-docx`、`/api/ai/*`、`/api/ingest/*`、`/api/livebook/*`、`/api/manim/*`）

## 核心特性

- **一站式 & 多学科**：统一 SQLite WAL 知识包底座，阶段 1 预置 1981 版《中学数学实验教材》完整数据包，支持 PDF / EPUB 自动导入后直接在顶部切换新学科图谱。
- **JetBrains Mono 字体**：Docker 镜像内置本地 `fonts-jetbrains-mono`，离线局域网下同样保持等宽清晰的排版体验。
- **多视图 k 图谱 + 静态导出/打印**：全景演绎图、公理生长树、因果聚焦图（含 0–5 掌握度热力映射）、公理目录表，支持无损 `.svg` / 2x `.png` / 矢量打印 PDF。
- **一键出 `.docx` 试卷**：后端集成 `python-docx` 组卷接口（`POST /api/exams/export-docx`），支持按选定 k 点自动汇总例题与习题并可选附带原书解答思路。
- **多模型 AI + `/阿基米德` 模式**：支持 Gemini、OpenAI、DeepSeek、OpenRouter 及本地 Ollama；GitHub Pages 版支持在浏览器本地安全配置 Key（仅存于 `localStorage`）直连对话。
- **PDF / EPUB 自动导入 6 阶段流水线（含 Manim）+ Livebook**：自动建图、抽题、生成 1080p Manim 脚本与挂载 Livebook 交互活页，详见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。

## 实验教材五位一体方法论与新学科接入规范

`k-system` 以阶段 1 的 1981 版《中学数学实验教材》（311 知识点、645 条演绎边、1,368 道例题、2,142 道习题、161 节 Manim 精讲视频）为质量标杆。后续新增任何学科（如电子工程、物理、计算机、化学等），均遵循以下 **「一学科一主线 · 多书籍填主线 · 五位一体」** 方法论：

### 1. 核心原则：一学科一主线，不同书籍填主线
- **唯一公理演绎主线**：每个学科应建立一条贯穿底层原理到高阶应用的唯一主线（`spine`），而非按书名拆成彼此割裂的孤岛图谱。
- **多教材协同填充**：同一学科下的不同经典教材/专著，作为**知识点来源、多书对照材料（`nodes[].materials[]`）与跨书演绎边**挂载到这条主线上，实现“主线定骨架，众书填血肉”。

### 2. 五位一体内容标准（对标原版数学）

| 支柱 | 原版《数学实验教材》标杆 | 新学科构建标准与硬约束 |
| :--- | :--- | :--- |
| **① 方法论（主线与角色）** | 3 条纵向主脉（`track: 0/1/2`）× 7 册认知跃迁（`turn`）；四类节点角色：`axiom`（33）、`theorem`（143）、`method`（120）、`bridge`（15） | 划分 3 条纵向主脉与分篇认知跃迁；每个节点明确归类为 `axiom`（公理/定律）、`theorem`（定理）、`method`（工程/解题方法）或 `bridge`（跨脉合流枢纽） |
| **② 演绎关系（DAG）** | 311 节点 × 645 条严格无环边（含 72 条跨脉边、140 条跨册边），**100% 附带 `EDGE_WHY` 推导因果** | 保持 0 环路 DAG；**每条边必须写清 `why` 演绎理由**（拒绝空连线）；同源驱动全景图、公理生长树（`PILLAR_META` 自动同步三脉）与预设主链（`PRESET_CHAINS`） |
| **③ 教材内容（精讲 + 默写）** | 单节点均长 ~3,200 字；纯 Unicode 数学符号；蓝 `(1)(2)` + 绿 `①②` 层级；平均 **11.4 处 `.kp-ans` 精准挖空** | 严禁残留原始 LaTeX `$...$`（前端零依赖渲染，统一用 `∫ ∑ ω ζ ≤ ≥ ≠ ≈ ± × · ² ³ ∞ √ ∠ Δ π Ω μ`）；仅对关键术语与核心公式包裹 `<span class="kp-ans ...">` 以支持「空白默写自测」，并附原书出处链接与「核心启示（原书思想）」 |
| **④ 例题习题（原题库）** | 按原书「节」组织 161 节，含完整「分析 + 解答」例题与三级梯度习题（`练习` → `习题 X.Y` → `复习题`） | 务必取材自真实原书并标明出处；`exercises[].n` 必须为纯数字序号（原书题号/页码以 `【...】` 置入题干前缀），确保无缝兼容「刷题打卡 / 七步带练 / 一键出试卷 / FSRS 复习」 |
| **⑤ 精讲视频（Manim）** | 161 节与题库 1:1 对齐，含页码、时长、概念与例习题排雷提要及 1080p Manim 直链，多知识点可共享一节 | 按主线章节生产 1080p Manim 精讲视频，通过 `VIDEO_SECTIONS` 与 `KP_VIDEO_MAP` 绑定到对应知识点 |

### 3. 新学科接入 4 步清单
1. **构建学科主线包**：按规范生成 `docs/subjects/<slug>.json`（包含 `subject`、`spine`、`source_books`、`nodes`、`edges`）。
2. **注册到学科索引**：在 `docs/subjects/index.json` 新增一条索引记录；前端顶部切换器会自动热加载到主画布，并同步刷新「公理生长树」三脉与「FSRS 篇目筛选」，无需修改页面模板。
3. **执行入库 QA 门禁**：校验 DAG 0 环路、100% 边含 `why`、正文/例习题/边理由中 **`$` 与原始 LaTeX 残留为 0**、所有挖空使用 `.kp-ans`、`exercises[].n` 为纯数字。
4. **持续增厚与可视化**：沿主线逐章补齐细粒度知识点与原书例习题，并按需配套 Livebook 互动实验室与 Manim 精讲视频。

## GitHub Actions 云端 Manim 渲染

仓库已配置 [`.github/workflows/manim-render.yml`](.github/workflows/manim-render.yml)（基于官方 `manimcommunity/manim:stable` 镜像 + `Noto Sans CJK` 与 `JetBrains Mono` 字体），公开仓库免费使用：
1. 在网页顶部点击 **`🎬 Manim`**，或直接前往 [Actions → Render Manim Explainer Video](https://github.com/cautonwong/k-system/actions/workflows/manim-render.yml) 点击 **Run workflow**。
2. 选择脚本（内置示例 `data/manim_scenes/demo_ftc_k_system.py` 或流水线生成的 `data/generated/<slug>/manim/sec_XXX.py`）与清晰度（`h`=1080p60 / `m`=720p30 / `l`=480p15）。
3. 渲染完成后可在 **Artifacts** 下载 MP4（保留 30 天）；勾选 `publish_release` 还会同步发布至 `manim-renders` Release 获取永久 MP4 直链。

## 项目级内置 Skills（`skills/`）

本仓库已内置两套核心 Agent 技能，供开发协作与后端 AI 流水线直接复用：
- [`skills/archimedes/SKILL.md`](skills/archimedes/SKILL.md)：`/阿基米德` 深度提问协议（零黑话原型起步、每轮单问、2 次卡壳熔断、5 枝概念树与支点卡片）。
- [`skills/edu-live-studio/SKILL.md`](skills/edu-live-studio/SKILL.md)：多轨教学可视化与 Livebook 活页工程化工作流（含 `scripts/pdf_intake.py`、`scripts/qa_gate.js` 与反流畅幻觉 0–5 掌握度规范）。

## 单知识点多教材 4 层堆栈（One Spine, Multi-Book Filling）

1. **一条学科公理主线（0 环 DAG + 100% 演绎边理由）**：每门学科先确立唯一主干演绎图谱，不同原著不再各自割裂成孤岛，而是按同一知识点 `id` 挂载进主线。
2. **多教材正文对照 (`materials[]`)**：单个知识点支持挂载多部经典教材，各自保留原书出处、页码、`.kp-ans` 空白默写自测与核心推导。
3. **分书例题习题 (`examples[]` / `exercises[]`)**：题库页签随所选教材自动联动切换，支持“全部教材题库”或“单本原著”独立刷题与七步带练。
4. **多卡精讲视频与多份 Livebook (`video_sections` + `livebooks[]`)**：同一知识点可同时关联多节 Manim 1080p 精讲与多份交互式 HTML5 实验活页。

## 电子 / 信号 / 控制工程 4 学科主线库（已验证数据）

围绕 Google Drive 电子工程原版书库构建了 4 条独立公理演绎主线与 1 条全贯通统一主线（`ee-unified-spine.json`），共 **284 个知识点**、**691 条严格无环演绎边**（596 条学科内边 + 95 条跨学科桥接边）、**2,159 份多教材对照正文**（平均 **7.60 本/KP**，单节点最低 ≥5 本，**100% 覆盖 `.kp-ans` 空白默写自测**，**100% 归类至规范四角色 `axiom`/`theorem`/`method`/`bridge`**）、**4,455 道分书例题与习题**（2,232 道例题 + 2,223 道习题，题号 100% 规范化）、覆盖 **130 部唯一原著/专著**，配套 **37 份 HTML5 交互 Livebook**（1 份总控台 + 每学科 9 份专项实验室）与 **34 节 1080p Manim 精讲脚本**：

| 学科主线 | 知识点 | 演绎边 | 多教材正文 | 单点最少书目 | 分书例题 / 习题 | 覆盖原著数 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 电路与模拟电子 (`ee-circuits-analog`) | 77 | 156 | 690 | 6 | 706 / 699 | 54 |
| 数字逻辑与高速硬件 (`ee-digital-hardware`) | 74 | 143 | 508 | 5 | 519 / 515 | 31 |
| 信号与系统及 DSP (`ee-signals-dsp`) | 67 | 143 | 531 | 6 | 558 / 552 | 28 |
| 自动控制与电力电子 (`ee-control-power`) | 66 | 154 | 430 | 6 | 449 / 457 | 24 |
| **四学科统一贯通主线 (`ee-unified-spine`)** | **284** | **691** | **2,159** | **5** | **2,232 / 2,223** | **130** |
