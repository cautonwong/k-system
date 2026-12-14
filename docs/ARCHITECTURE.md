# k-system 架构与流水线设计

## 1. 核心定位

`k-system`（`k short for knowledge`）是一站式、多学科、AI 深度驱动的知识体系平台：
- **阶段 1 种子学科**：1981 版《中学数学实验教材》（7 册 45 章 161 节，311 知识点、645 条演绎边、3,510 道原书真题、161 节 1080p Manim 精讲视频）。
- **局域网容器化**：`docker compose up -d` 监听 `0.0.0.0:8080`，镜像内预装 `fonts-jetbrains-mono`，离线局域网可用。
- **多学科底座**：SQLite WAL 统一承载 `subjects / k_nodes / k_edges / k_sections / k_problems / ai_models / ingest_jobs / livebook_overlays`。

## 2. 「我们的流程」——PDF / EPUB 自动化导入流水线（6 阶段 + SSE 实时进度）

导入任意学科的 `PDF` / `EPUB` 后，流水线按以下 6 阶段推进，并实时推送进度百分比、当前章节日志与中间产物：

1. **原书解析与分节切分（`intake`）**：提取目录树、分册/章节结构与逐页文本（扫描版自动走 OCR / 多模态页解析）；可衔接 `ontology-anything` 精确页码定位与真值核验。
2. **k 点原子化抽取（`kp_extract`）**：按节抽取概念、公理、定理、方法节点，生成支持红/白默写自测的教材核心正文（可选导出 XeLaTeX 红/白必备手册 PDF）。
3. **公理演绎建图（`graph_build`）**：推理每个 k 点的前置公理依据与下游衍生推论，标出跨册/跨章枢纽、拓扑深度与每条边的 `why_reason`，校验无环并构建水平分册图 + 公理生长树。
4. **全量真题抽取与挂接（`problem_bank`）**：不截断提取每一节原书例题、习题与解答思路，精确挂接至对应 k 点，直接驱动 `.docx` 一键出试卷。
5. **Manim 精讲视频自动化流水线（`manim_video`）**：按节生成分镜脚本 → 中文 TTS 配音 → 1080p Manim 渲染 → 音画字幕合成与视觉质检 → 自动挂接至对应 k 点与「公理溯源微课播单」。
6. **Livebook 交互活页挂载（`livebook_overlay`）**：借鉴 `github.com/derekfuture/livebook`「让课本活起来」与 `edu-live-studio` 工程化路由（`livebook-pdf-3d` / `threejs-interactive` / `explorable-2d` / 反流畅幻觉 `lecture-v4`），版权书页本地导入不入库，按页码/k 点叠加学科交互活页，实现「左侧原书活页交互 + 右侧公理图谱与 `/阿基米德` 追问联动」。

## 3. 与 `edu-live-studio` 技能体系的融合点

- **真值优先与自动质检门禁**：生成交互活页与 Manim 视频前先用 SymPy/Python 校验公式与数值，产出后走无头浏览器 `qa_gate`（零报错、无遮挡、无标签重叠）。
- **反流畅幻觉学习闭环**：将 `/阿基米德` 追问与 `0–5` 掌握度账本（当日最高 `2/5`，跨天无提示迁移才升级 `4/5`）接入 k 图谱热力视图，让薄弱公理链一目了然。
