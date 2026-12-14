from __future__ import annotations

import json
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..db import get_conn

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


@router.get("/stages")
def list_pipeline_stages() -> list[dict]:
    return PIPELINE_STAGES


@router.get("/jobs")
def list_jobs() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM ingest_jobs ORDER BY created_at DESC LIMIT 50").fetchall()
    return [dict(r) for r in rows]


@router.post("/jobs")
def create_job(req: IngestJobCreate) -> dict:
    job_id = uuid.uuid4().hex[:12]
    logs = [{"stage": "intake", "message": f"Queued {req.filename} ({req.file_type}) for {req.subject_slug}"}]
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO ingest_jobs (id, filename, file_type, subject_slug, status, current_stage, progress_pct, logs_json) VALUES (?, ?, ?, ?, 'queued', 'intake', 0, ?)",
            (job_id, req.filename, req.file_type, req.subject_slug, json.dumps(logs, ensure_ascii=False)),
        )
        conn.commit()
    return {"id": job_id, "status": "queued", "stages": PIPELINE_STAGES}


@router.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM ingest_jobs WHERE id = ?", (job_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Job not found")
    d = dict(row)
    d["logs"] = json.loads(d.pop("logs_json", "[]"))
    return d
