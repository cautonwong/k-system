# k-system

`k short for knowledge` — 一站式、多学科、AI 深度驱动的知识体系平台。

- **在线演示（GitHub Pages · 阶段 1 数学 311 知识点）**：https://cautonwong.github.io/k-system/
- **项目看板（GitHub Projects）**：https://github.com/users/cautonwong/projects/7
- **架构与流水线说明**：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 快速启动（Docker 局域网部署）

```bash
cp .env.example .env
docker compose up -d --build
```

启动后局域网内任意设备访问 `http://<宿主机IP>:8080`：
- `/`：阶段 1 数学 311 知识点交互图谱（水平分册视图 + 公理生长树 + 教材红/白自测 + 3,510 真题 + 161 节 Manim 视频）
- `/docs`：FastAPI 自动交互 API 文档（`/api/subjects`、`/api/subjects/{slug}/graph`、`/api/subjects/{slug}/nodes/{kp_num}`、`/api/exams/export-docx`、`/api/ai/models`、`/api/ai/archimedes-prompt/{slug}/{kp_num}`、`/api/ingest/stages`）

## 核心特性

- **一站式 & 多学科**：统一 SQLite WAL 知识包底座，阶段 1 预置 1981 版《中学数学实验教材》完整数据包，支持任意新学科接入。
- **JetBrains Mono 字体**：Docker 镜像内置本地 `fonts-jetbrains-mono`，离线局域网下同样保持等宽清晰的排版体验。
- **多视图 k 图谱**：水平分册视图、公理生长树视图，及后续扩展视图（力导向星图 / 局部 Ego 雷达 / 掌握度热力图）。
- **一键出 `.docx` 试卷**：后端已集成 `python-docx` 组卷接口（`POST /api/exams/export-docx`），支持按选定 k 点自动汇总例题与习题并可选附带原书解答思路。
- **多模型 AI + `/阿基米德` 模式**：支持配置不同 OpenAI-compatible 模型槽位，针对每个 k 点自动注入真实前置公理链进行 `/阿基米德` 深度追问。
- **PDF / EPUB 自动导入流水线（含 Manim）+ Livebook**：6 阶段自动建图、抽题、生成 Manim 精讲视频与挂载 Livebook 交互活页，详见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。

## 项目级内置 Skills（`skills/`）

本仓库已内置两套核心 Agent 技能，供开发协作与后端 AI 流水线直接复用：
- [`skills/archimedes/SKILL.md`](skills/archimedes/SKILL.md)：`/阿基米德` 深度提问协议（零黑话原型起步、每轮单问、2 次卡壳熔断、5 枝概念树与支点卡片）。
- [`skills/edu-live-studio/SKILL.md`](skills/edu-live-studio/SKILL.md)：多轨教学可视化与 Livebook 活页工程化工作流（含 `scripts/pdf_intake.py`、`scripts/qa_gate.js` 与反流畅幻觉 0–5 掌握度规范）。
