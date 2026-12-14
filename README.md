# k-system

`k short for knowledge` — 一站式、多学科、AI 深度驱动的知识体系平台。

- **在线演示（GitHub Pages · 阶段 1 数学 311 知识点）**：https://cautonwong.github.io/k-system/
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

## GitHub Actions 云端 Manim 渲染

仓库已配置 [`.github/workflows/manim-render.yml`](.github/workflows/manim-render.yml)（基于官方 `manimcommunity/manim:stable` 镜像 + `Noto Sans CJK` 与 `JetBrains Mono` 字体），公开仓库免费使用：
1. 在网页顶部点击 **`🎬 Manim`**，或直接前往 [Actions → Render Manim Explainer Video](https://github.com/cautonwong/k-system/actions/workflows/manim-render.yml) 点击 **Run workflow**。
2. 选择脚本（内置示例 `data/manim_scenes/demo_ftc_k_system.py` 或流水线生成的 `data/generated/<slug>/manim/sec_XXX.py`）与清晰度（`h`=1080p60 / `m`=720p30 / `l`=480p15）。
3. 渲染完成后可在 **Artifacts** 下载 MP4（保留 30 天）；勾选 `publish_release` 还会同步发布至 `manim-renders` Release 获取永久 MP4 直链。

## 项目级内置 Skills（`skills/`）

本仓库已内置两套核心 Agent 技能，供开发协作与后端 AI 流水线直接复用：
- [`skills/archimedes/SKILL.md`](skills/archimedes/SKILL.md)：`/阿基米德` 深度提问协议（零黑话原型起步、每轮单问、2 次卡壳熔断、5 枝概念树与支点卡片）。
- [`skills/edu-live-studio/SKILL.md`](skills/edu-live-studio/SKILL.md)：多轨教学可视化与 Livebook 活页工程化工作流（含 `scripts/pdf_intake.py`、`scripts/qa_gate.js` 与反流畅幻觉 0–5 掌握度规范）。
