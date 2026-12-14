from __future__ import annotations

import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..db import get_conn

router = APIRouter(prefix="/api", tags=["livebook-mastery"])


class MasteryUpdate(BaseModel):
    level: int = Field(..., ge=0, le=5)
    fulcrum_card_md: str = ""


class LivebookOverlayIn(BaseModel):
    page_num: int = Field(default=1, ge=1)
    lesson_slug: str
    bbox_json: dict = Field(default_factory=dict)
    html_path: str = ""


@router.get("/mastery/{slug}")
def list_mastery(slug: str) -> dict[str, dict]:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail="Subject not found")
        rows = conn.execute(
            "SELECT kp_num, level, fulcrum_card_md, updated_at FROM kp_mastery WHERE subject_id = ?",
            (subj["id"],),
        ).fetchall()
    return {str(r["kp_num"]): dict(r) for r in rows}


@router.post("/mastery/{slug}/{kp_num}")
def upsert_mastery(slug: str, kp_num: int, req: MasteryUpdate) -> dict:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail="Subject not found")
        conn.execute(
            """INSERT INTO kp_mastery (subject_id, kp_num, level, fulcrum_card_md, updated_at)
               VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
               ON CONFLICT(subject_id, kp_num) DO UPDATE SET
                 level=excluded.level,
                 fulcrum_card_md=CASE WHEN excluded.fulcrum_card_md != '' THEN excluded.fulcrum_card_md ELSE kp_mastery.fulcrum_card_md END,
                 updated_at=CURRENT_TIMESTAMP""",
            (subj["id"], kp_num, req.level, req.fulcrum_card_md),
        )
        conn.commit()
    return {"kp_num": kp_num, "level": req.level, "status": "saved"}


@router.get("/livebook/{slug}/{kp_num}")
def list_livebook_overlays(slug: str, kp_num: int) -> list[dict]:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail="Subject not found")
        rows = conn.execute(
            "SELECT id, kp_num, page_num, lesson_slug, bbox_json, html_path, created_at FROM livebook_overlays WHERE subject_id = ? AND kp_num = ? ORDER BY page_num, id",
            (subj["id"], kp_num),
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["bbox"] = json.loads(d.pop("bbox_json", "{}"))
        out.append(d)
    return out


@router.post("/livebook/{slug}/{kp_num}")
def add_livebook_overlay(slug: str, kp_num: int, req: LivebookOverlayIn) -> dict:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail="Subject not found")
        cur = conn.execute(
            "INSERT INTO livebook_overlays (subject_id, kp_num, page_num, lesson_slug, bbox_json, html_path) VALUES (?, ?, ?, ?, ?, ?)",
            (subj["id"], kp_num, req.page_num, req.lesson_slug, json.dumps(req.bbox_json, ensure_ascii=False), req.html_path),
        )
        conn.commit()
    return {"id": cur.lastrowid, "kp_num": kp_num, "lesson_slug": req.lesson_slug, "status": "linked"}
