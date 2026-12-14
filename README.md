# k-system

`k short for knowledge` — 一站式、多学科、AI 深度驱动的知识体系平台。

- **在线演示（阶段 1 · 数学 311 知识点公理演绎图谱）**：https://cautonwong.github.io/k-system/
- **仓库地址**：https://github.com/cautonwong/k-system

## 核心特性

- **一站式与多学科**：统一知识图谱数据模型，阶段 1 以 Google Drive《中学数学实验教材》（1981 原版重排，7 册 311 知识点、645 条演绎边、3,510 道原书真题、161 节 Manim 精讲视频）为种子学科，平滑扩展至物理、化学、计算机等任意学科。
- **AI 深度驱动**：支持多模型配置、单点上下文对话与 `/阿基米德` 深度追问模式（改造自 `/grill-me`，依托真实前置公理依赖树进行每轮单问、极限逼近与反例归谬）。
- **本地化与局域网部署**：Docker Compose 一键部署，支持局域网访问，全局采用 **JetBrains Mono** 字体。
- **自动化导入与 Livebook 融合**：支持导入自有 `PDF` / `EPUB` 教材自动走全流程建图并实时展示进度，后续融合 [derekfuture/livebook](https://github.com/derekfuture/livebook) 的「一页一活页」交互式课本范式。

## 规划路线图（Roadmap）

- [x] **阶段 1 种子图谱**：《中学数学实验教材》311 知识点水平分册图 + 公理生长树 + 教材正文 + 全量 3,510 真题 + 161 节 Manim 精讲播单（已部署至 GitHub Pages）
- [ ] **多种 k 图谱视图**
  - [x] 水平分册视图
  - [x] 知识树视图（公理生长树）
  - [ ] 扩展视图（力导向星图 / 局部 Ego 雷达图 / 掌握度热力视图）
- [ ] **k 点静态图谱导出与打印**（无损 SVG / 300 DPI PNG / A4-A3 矢量 PDF）
- [ ] **一键出试卷功能**（按单点 / 公理链 / 章节选题，导出含原生公式的 `.docx` 学生卷与解析卷）
- [ ] **AI 对话框与多模型设置**
  - [ ] 可配置不同 AI Models（OpenAI / Gemini / Claude / DeepSeek / 本地 Ollama）
  - [ ] 针对每个 k 点自动注入上下文进行 AI 对话
  - [ ] `/阿基米德` 提问-答复深度对话模式
- [ ] **PDF / EPUB 自动导入流水线**（目录切分 → k 点抽取 → 公理建边 → 题库提取，带实时进度看板）
- [ ] **Livebook 交互式活页教材**（借鉴 `github.com/derekfuture/livebook`，版权书页本地导入，按页码/k 点挂载交互活页）
- [ ] **Docker Compose 局域网部署与 JetBrains Mono 本地字体打包**
