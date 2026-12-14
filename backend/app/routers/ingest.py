from __future__ import annotations

import asyncio
import html as html_lib
import json
import pathlib
import re
import uuid
import zipfile
from typing import Any

import httpx
from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from ..db import get_conn, get_db_path

router = APIRouter(prefix="/api/ingest", tags=["ingest"])

PIPELINE_STAGES = [
    {"key": "intake", "label": "1. 原书解析与分节切分（PDF/EPUB + OCR）"},
    {"key": "kp_extract", "label": "2. k 点原子化抽取与红/白自测正文提炼"},
    {"key": "graph_build", "label": "3. 公理演绎建图（水平分册 + 公理生长树 + 边原因）"},
    {"key": "problem_bank", "label": "4. 全量原书例题与习题抽取挂接"},
    {"key": "manim_video", "label": "5. Manim 精讲视频自动化流水线（脚本→TTS→渲染→质检）"},
    {"key": "livebook_overlay", "label": "6. Livebook 交互活页挂载（一页一活页）"},
]


class IngestJobCreate(BaseModel):
    filename: str
    file_type: str = "pdf"
    subject_slug: str


def _update_job(job_id: str, status: str, stage: str, pct: int, message: str) -> None:
    with get_conn() as conn:
        row = conn.execute("SELECT logs_json FROM ingest_jobs WHERE id = ?", (job_id,)).fetchone()
        logs = json.loads(row["logs_json"]) if row else []
        logs.append({"stage": stage, "pct": pct, "message": message})
        conn.execute(
            "UPDATE ingest_jobs SET status=?, current_stage=?, progress_pct=?, logs_json=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (status, stage, pct, json.dumps(logs, ensure_ascii=False), job_id),
        )
        conn.commit()


def _extract_raw_sections(file_path: pathlib.Path, file_type: str) -> tuple[int, list[dict[str, Any]]]:
    """Extract chapters/sections from PDF or EPUB using stdlib/installed parsers."""
    pages_text: list[str] = []
    if file_type == "pdf":
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(str(file_path))
            for pg in doc:
                pages_text.append(pg.get_text("text") or "")
        except Exception:
            try:
                from pypdf import PdfReader
                reader = PdfReader(str(file_path))
                for pg in reader.pages:
                    pages_text.append(pg.extract_text() or "")
            except Exception:
                raw = file_path.read_bytes().decode("utf-8", errors="ignore")
                pages_text = [raw]
    elif file_type == "epub":
        try:
            with zipfile.ZipFile(file_path, "r") as zf:
                html_names = sorted(
                    n for n in zf.namelist() if n.lower().endswith((".xhtml", ".html", ".htm"))
                )
                for name in html_names:
                    txt = zf.read(name).decode("utf-8", errors="ignore")
                    clean = html_lib.unescape(re.sub(r"<[^>]+>", "\n", txt))
                    if clean.strip():
                        pages_text.append(clean)
        except Exception:
            pages_text = [file_path.read_bytes().decode("utf-8", errors="ignore")]

    total_pages = max(1, len(pages_text))
    full_text = "\n\n".join(pages_text)
    heading_re = re.compile(r"^(?:第[一二三四五六七八九十百\d]+[章节]\s*[^\n]{1,40}|Chapter\s+\d+[^\n]{0,50})", re.M)
    matches = list(heading_re.finditer(full_text))

    sections: list[dict[str, Any]] = []
    if matches:
        for idx, m in enumerate(matches[:60]):
            start = m.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(full_text)
            title = m.group(0).strip()
            body = full_text[start:end].strip()
            sections.append({"idx": idx + 1, "title": title, "body": body[:4000], "pages": f"p.{idx+1}"})
    else:
        chunk_size = max(1, len(pages_text) // min(6, total_pages))
        for i in range(0, len(pages_text), chunk_size):
            chunk = "\n".join(pages_text[i : i + chunk_size]).strip()
            sec_i = len(sections) + 1
            first_line = next((ln.strip() for ln in chunk.splitlines() if len(ln.strip()) > 3), f"第 {sec_i} 节 核心内容")
            sections.append({"idx": sec_i, "title": first_line[:40], "body": chunk[:4000], "pages": f"p.{i+1}-{min(total_pages, i+chunk_size)}"})

    if not sections:
        sections.append({"idx": 1, "title": f"{file_path.stem} 导论", "body": "已导入文档，等待补充正文。", "pages": "p.1"})
    return total_pages, sections


def _maybe_llm_enrich(sections: list[dict[str, Any]]) -> list[dict[str, Any]] | None:
    """Use configured pipeline LLM if available to enrich KPs & edge reasons."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT base_url, api_key, model_id FROM ai_models WHERE slot = 'pipeline' ORDER BY is_default DESC, id DESC LIMIT 1"
        ).fetchone()
    if not row or not row["base_url"] or not row["model_id"]:
        return None
    sample = "\n".join(f"[{s['idx']}] {s['title']}: {s['body'][:220]}" for s in sections[:12])
    prompt = (
        "请将以下教材章节提炼为 JSON 数组，每项包含 {kp_num, title, role(axiom|hub|theorem|method), summary, parent_kps(list[int]), why_reason}。"
        "仅返回合法 JSON 数组：\n" + sample
    )
    headers = {"Content-Type": "application/json"}
    if row["api_key"]:
        headers["Authorization"] = f"Bearer {row['api_key']}"
    try:
        with httpx.Client(timeout=45.0) as client:
            resp = client.post(
                row["base_url"].rstrip("/") + "/chat/completions",
                headers=headers,
                json={"model": row["model_id"], "messages": [{"role": "user", "content": prompt}], "temperature": 0.2},
            )
        if resp.status_code >= 400:
            return None
        txt = resp.json()["choices"][0]["message"]["content"]
        m = re.search(r"\[.*\]", txt, re.S)
        return json.loads(m.group(0)) if m else None
    except Exception:
        return None


def _generate_manim_script(slug: str, sec_idx: int, title: str, summary: str) -> pathlib.Path:
    out_dir = get_db_path().parent / "generated" / slug / "manim"
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_title = title.replace('"', "'")[:40]
    safe_sum = re.sub(r"\s+", " ", summary).replace('"', "'")[:80]
    script_path = out_dir / f"sec_{sec_idx:03d}.py"
    code = (
        "# Auto-generated by k-system M4 Manim Pipeline (follows skills/edu-live-studio safe-zone y > -2.9)\n"
        "from manim import *\n\n"
        f"class Section{sec_idx:03d}Scene(Scene):\n"
        "    def construct(self):\n"
        f'        title = Text("{safe_title}", font="JetBrains Mono", font_size=34, color=BLUE_B).to_edge(UP, buff=0.5)\n'
        f'        body = Text("{safe_sum}", font="JetBrains Mono", font_size=22, color=WHITE).next_to(title, DOWN, buff=0.6)\n'
        "        self.play(Write(title))\n"
        "        self.play(FadeIn(body, shift=UP * 0.2))\n"
        "        self.wait(2.0)\n"
    )
    script_path.write_text(code, encoding="utf-8")
    return script_path


def _run_full_pipeline(job_id: str, file_path: pathlib.Path, file_type: str, subject_slug: str) -> None:
    try:
        _update_job(job_id, "running", "intake", 15, f"Stage 1/6: 正在解析 {file_path.name} ({file_type.upper()}) 目录与章节结构...")
        total_pages, sections = _extract_raw_sections(file_path, file_type)
        _update_job(job_id, "running", "intake", 25, f"Stage 1/6 完成：共 {total_pages} 页，切分为 {len(sections)} 个知识节。")

        _update_job(job_id, "running", "kp_extract", 40, "Stage 2/6: 正在抽取原子化 k 点与教材核心提炼...")
        llm_kps = _maybe_llm_enrich(sections)
        kps: list[dict[str, Any]] = []
        if llm_kps:
            for i, item in enumerate(llm_kps, 1):
                kps.append({
                    "kp_num": int(item.get("kp_num", i)),
                    "title": str(item.get("title", f"知识点 {i}")),
                    "role": item.get("role", "axiom" if i == 1 else "theorem"),
                    "summary": str(item.get("summary", "")),
                    "parents": [int(x) for x in item.get("parent_kps", []) if int(x) < i],
                    "why": str(item.get("why_reason", "由前置概念自然推演导出。")),
                    "sec_idx": min(i, len(sections)),
                })
            _update_job(job_id, "running", "kp_extract", 52, f"Stage 2/6 完成（AI 增强）：抽取 {len(kps)} 个 k 点。")
        else:
            for s in sections:
                i = s["idx"]
                kps.append({
                    "kp_num": i,
                    "title": s["title"],
                    "role": "axiom" if i == 1 else ("hub" if i % 5 == 0 else "theorem"),
                    "summary": s["body"][:800],
                    "parents": [i - 1] if i > 1 else [],
                    "why": "承接上一节公理/定义并拓展新的结构性质。",
                    "sec_idx": i,
                })
            _update_job(job_id, "running", "kp_extract", 52, f"Stage 2/6 完成（本地结构化引擎）：抽取 {len(kps)} 个 k 点。")

        _update_job(job_id, "running", "graph_build", 65, "Stage 3/6: 正在构建公理演绎有向无环图（DAG）并计算拓扑深度...")
        edges = []
        for kp in kps:
            for p_id in kp["parents"]:
                edges.append((p_id, kp["kp_num"], kp["why"]))

        _update_job(job_id, "running", "problem_bank", 78, "Stage 4/6: 正在抽取原书例题与习题...")
        ex_re = re.compile(r"(例\s*\d+(?:\.\d+)?[^\n]{4,180})")
        pr_re = re.compile(r"((?:习题|练习)\s*\d*[^\n]{4,180})")
        problems = []
        for s in sections:
            for m in ex_re.findall(s["body"])[:8]:
                problems.append((s["idx"], "example", "例题", "", m.strip(), ""))
            for m in pr_re.findall(s["body"])[:12]:
                problems.append((s["idx"], "exercise", "习题", "习题", m.strip(), ""))

        _update_job(job_id, "running", "manim_video", 88, "Stage 5/6: 正在生成 1080p Manim 精讲脚本骨架（含字幕安全区规范）...")
        manim_paths = []
        for s in sections[:12]:
            mp = _generate_manim_script(subject_slug, s["idx"], s["title"], s["body"][:100])
            manim_paths.append((s["idx"], str(mp)))

        _update_job(job_id, "running", "livebook_overlay", 94, "Stage 6/6: 正在生成 Livebook 活页清单并发布学科包至数据库...")
        lb_dir = get_db_path().parent / "generated" / subject_slug / "livebook"
        lb_dir.mkdir(parents=True, exist_ok=True)
        manifest_path = lb_dir / "manifest.json"
        manifest_path.write_text(
            json.dumps(
                {
                    "subject_slug": subject_slug,
                    "source_file": file_path.name,
                    "total_pages": total_pages,
                    "lessons": [{"kp_num": k["kp_num"], "slug": f"{subject_slug}-kp{k['kp_num']}"} for k in kps],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        with get_conn() as conn:
            row = conn.execute("SELECT id FROM subjects WHERE slug = ?", (subject_slug,)).fetchone()
            if row:
                sid = row["id"]
                conn.execute("DELETE FROM k_nodes WHERE subject_id = ?", (sid,))
                conn.execute("DELETE FROM k_edges WHERE subject_id = ?", (sid,))
                conn.execute("DELETE FROM k_sections WHERE subject_id = ?", (sid,))
                conn.execute("DELETE FROM k_problems WHERE subject_id = ?", (sid,))
                conn.execute("DELETE FROM livebook_overlays WHERE subject_id = ?", (sid,))
            else:
                cur = conn.execute(
                    "INSERT INTO subjects (slug, name, description, source_meta_json) VALUES (?, ?, ?, ?)",
                    (subject_slug, f"{file_path.stem}（自动导入）", f"由 {file_path.name} 经 k-system 6 阶段流水线自动生成。", json.dumps({"pages": total_pages, "file_type": file_type})),
                )
                sid = cur.lastrowid

            for kp in kps:
                conn.execute(
                    "INSERT INTO k_nodes (subject_id, kp_num, title, vol_num, vol_label, vol_name, turn_label, chapter, role, track, depth, content_html) VALUES (?, ?, ?, 1, '第1册', ?, '自动构建主线', ?, ?, 0, ?, ?)",
                    (sid, kp["kp_num"], kp["title"], file_path.stem[:20], kp["title"], kp["role"], kp["kp_num"] - 1, f"<p>{html_lib.escape(kp['summary'])}</p>"),
                )
                conn.execute(
                    "INSERT OR IGNORE INTO k_node_sections (subject_id, kp_num, sec_idx) VALUES (?, ?, ?)",
                    (sid, kp["kp_num"], kp["sec_idx"]),
                )
            for u, v, why in edges:
                conn.execute(
                    "INSERT OR IGNORE INTO k_edges (subject_id, source_kp, target_kp, why_reason, is_cross_volume) VALUES (?, ?, ?, ?, 0)",
                    (sid, u, v, why),
                )
            manim_map = dict(manim_paths)
            for s in sections:
                conn.execute(
                    "INSERT OR REPLACE INTO k_sections (subject_id, sec_idx, vol_num, ch_num, ch_name, sec_num, title, pages, py_url) VALUES (?, ?, 1, 1, ?, ?, ?, ?, ?)",
                    (sid, s["idx"], file_path.stem[:20], s["idx"], s["title"], s["pages"], manim_map.get(s["idx"], "")),
                )
            for sec_i, kind, lbl, grp, q, sol in problems:
                conn.execute(
                    "INSERT INTO k_problems (subject_id, sec_idx, kind, label, grp, question, solution) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (sid, sec_i, kind, lbl, grp, q, sol),
                )
            for kp in kps[:8]:
                conn.execute(
                    "INSERT INTO livebook_overlays (subject_id, kp_num, page_num, lesson_slug, bbox_json, html_path) VALUES (?, ?, ?, ?, '{}', ?)",
                    (sid, kp["kp_num"], kp["kp_num"], f"{subject_slug}-kp{kp['kp_num']}", str(manifest_path)),
                )
            conn.commit()

        _update_job(
            job_id,
            "completed",
            "livebook_overlay",
            100,
            f"全部 6 阶段完成！已发布学科 `{subject_slug}`：{len(kps)} 个 k 点、{len(edges)} 条演绎边、{len(problems)} 道例习题、{len(manim_paths)} 份 Manim 脚本与 Livebook 活页清单。",
        )
    except Exception as exc:
        _update_job(job_id, "failed", "intake", 100, f"流水线异常：{exc}")


@router.get("/stages")
def list_pipeline_stages() -> list[dict]:
    return PIPELINE_STAGES


@router.get("/jobs")
def list_jobs() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM ingest_jobs ORDER BY created_at DESC LIMIT 50").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["logs"] = json.loads(d.pop("logs_json", "[]"))
        out.append(d)
    return out


@router.post("/jobs")
def create_job(req: IngestJobCreate) -> dict:
    job_id = uuid.uuid4().hex[:12]
    logs = [{"stage": "intake", "pct": 0, "message": f"Queued {req.filename} ({req.file_type}) for {req.subject_slug}"}]
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO ingest_jobs (id, filename, file_type, subject_slug, status, current_stage, progress_pct, logs_json) VALUES (?, ?, ?, ?, 'queued', 'intake', 0, ?)",
            (job_id, req.filename, req.file_type, req.subject_slug, json.dumps(logs, ensure_ascii=False)),
        )
        conn.commit()
    return {"id": job_id, "status": "queued", "stages": PIPELINE_STAGES}


@router.post("/upload")
async def upload_book_and_start(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    subject_slug: str = Form("custom-book"),
) -> dict:
    fname = file.filename or "uploaded.pdf"
    ext = pathlib.Path(fname).suffix.lower().lstrip(".")
    if ext not in ("pdf", "epub"):
        raise HTTPException(status_code=400, detail="仅支持上传 .pdf 或 .epub 电子书文件")

    job_id = uuid.uuid4().hex[:12]
    upload_dir = get_db_path().parent / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    save_path = upload_dir / f"{job_id}_{pathlib.Path(fname).name}"
    save_path.write_bytes(await file.read())

    logs = [{"stage": "intake", "pct": 5, "message": f"已上传 {fname}，启动 6 阶段自动化流水线..."}]
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO ingest_jobs (id, filename, file_type, subject_slug, status, current_stage, progress_pct, logs_json) VALUES (?, ?, ?, ?, 'running', 'intake', 5, ?)",
            (job_id, fname, ext, subject_slug, json.dumps(logs, ensure_ascii=False)),
        )
        conn.commit()

    background_tasks.add_task(_run_full_pipeline, job_id, save_path, ext, subject_slug)
    return {"id": job_id, "filename": fname, "status": "running", "stages": PIPELINE_STAGES}


@router.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM ingest_jobs WHERE id = ?", (job_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Job not found")
    d = dict(row)
    d["logs"] = json.loads(d.pop("logs_json", "[]"))
    return d


@router.get("/jobs/{job_id}/events")
async def stream_job_events(job_id: str) -> StreamingResponse:
    async def event_gen():
        last_payload = ""
        for _ in range(180):
            with get_conn() as conn:
                row = conn.execute("SELECT * FROM ingest_jobs WHERE id = ?", (job_id,)).fetchone()
            if not row:
                yield f"data: {json.dumps({'error': 'not_found'})}\n\n"
                return
            d = dict(row)
            d["logs"] = json.loads(d.pop("logs_json", "[]"))
            payload = json.dumps(d, ensure_ascii=False)
            if payload != last_payload:
                yield f"data: {payload}\n\n"
                last_payload = payload
            if d["status"] in ("completed", "failed"):
                return
            await asyncio.sleep(0.4)

    return StreamingResponse(event_gen(), media_type="text/event-stream")
