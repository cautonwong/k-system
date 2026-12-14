from __future__ import annotations

import asyncio
import json
import pathlib
import uuid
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


def _run_intake_probe(job_id: str, file_path: pathlib.Path, file_type: str) -> None:
    size_kb = round(file_path.stat().st_size / 1024, 1)
    _update_job(job_id, "running", "intake", 15, f"已接收文件 {file_path.name} ({size_kb} KB)，正在解析目录与页数...")
    detail = f"文件已就绪 ({file_type.upper()}, {size_kb} KB)"
    if file_type == "pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(file_path))
            detail = f"PDF 解析成功：共 {len(reader.pages)} 页，准备切分章节与抽取 k 点。"
        except Exception as exc:
            detail = f"PDF 已存档（待安装 pypdf/pymupdf 深度解析：{exc}）。"
    _update_job(job_id, "awaiting_llm", "kp_extract", 25, f"{detail} 请确认 AI 设置中的 pipeline 模型槽位后触发全自动 6 阶段建图与 Manim 渲染。")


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

    logs = [{"stage": "intake", "pct": 5, "message": f"已上传 {fname}，进入 6 阶段自动化流水线..."}]
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO ingest_jobs (id, filename, file_type, subject_slug, status, current_stage, progress_pct, logs_json) VALUES (?, ?, ?, ?, 'running', 'intake', 5, ?)",
            (job_id, fname, ext, subject_slug, json.dumps(logs, ensure_ascii=False)),
        )
        conn.commit()

    background_tasks.add_task(_run_intake_probe, job_id, save_path, ext)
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
        for _ in range(120):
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
            if d["status"] in ("completed", "failed", "awaiting_llm"):
                return
            await asyncio.sleep(0.5)

    return StreamingResponse(event_gen(), media_type="text/event-stream")
