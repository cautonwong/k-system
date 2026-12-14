from __future__ import annotations

import time
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..db import get_conn

router = APIRouter(prefix="/api/fsrs", tags=["fsrs"])

RATING_TO_MASTERY = {1: 1, 2: 2, 3: 4, 4: 5}


class FsrsReviewRequest(BaseModel):
    rating: Literal[1, 2, 3, 4] = Field(description="1=Again, 2=Hard, 3=Good, 4=Easy")


def _schedule_fsrs(
    stability: float, difficulty: float, reps: int, lapses: int, rating: int
) -> tuple[float, float, int, int, float]:
    """Compute next FSRS stability (days), difficulty (1-10), reps, lapses, and interval_days."""
    if reps == 0:
        init_s = {1: 0.25, 2: 0.8, 3: 2.4, 4: 5.5}[rating]
        init_d = {1: 7.2, 2: 6.1, 3: 5.0, 4: 3.6}[rating]
        return init_s, init_d, 1, (1 if rating == 1 else 0), init_s

    d = min(10.0, max(1.0, difficulty + {1: 0.9, 2: 0.35, 3: -0.15, 4: -0.55}[rating]))
    if rating == 1:
        s = max(0.25, stability * 0.35)
        return s, d, reps + 1, lapses + 1, s

    factor = {2: 1.2, 3: 2.15, 4: 3.1}[rating] * (1.25 - (d - 1.0) * 0.04)
    s = min(365.0, max(0.5, stability * max(1.1, factor)))
    return s, d, reps + 1, lapses, s


@router.get("/{slug}/due")
def get_due_cards(slug: str, limit: int = 20) -> dict:
    now = time.time()
    with get_conn() as conn:
        subj = conn.execute("SELECT id, slug, name FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail=f"Subject not found: {slug}")
        sid = subj["id"]
        rows = conn.execute(
            """SELECT n.kp_num, n.title, n.vol_label, n.chapter,
                      COALESCE(f.stability, 0.5) AS stability,
                      COALESCE(f.difficulty, 5.0) AS difficulty,
                      COALESCE(f.reps, 0) AS reps,
                      COALESCE(f.lapses, 0) AS lapses,
                      COALESCE(f.due_ts, 0) AS due_ts,
                      COALESCE(m.level, 0) AS mastery_level
               FROM k_nodes n
               LEFT JOIN fsrs_cards f ON f.subject_id = n.subject_id AND f.kp_num = n.kp_num
               LEFT JOIN kp_mastery m ON m.subject_id = n.subject_id AND m.kp_num = n.kp_num
               WHERE n.subject_id = ? AND (f.due_ts IS NULL OR f.due_ts <= ?)
               ORDER BY CASE WHEN f.due_ts IS NOT NULL THEN 0 ELSE 1 END, f.due_ts ASC, n.kp_num ASC
               LIMIT ?""",
            (sid, now, max(1, min(limit, 100))),
        ).fetchall()
        reviewed_total = conn.execute(
            "SELECT COUNT(*) FROM fsrs_cards WHERE subject_id = ?", (sid,)
        ).fetchone()[0]
    return {
        "subject": dict(subj),
        "reviewed_total": reviewed_total,
        "due_cards": [dict(r) for r in rows],
    }


@router.post("/{slug}/{kp_num}/review")
def review_card(slug: str, kp_num: int, req: FsrsReviewRequest) -> dict:
    now = time.time()
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail=f"Subject not found: {slug}")
        sid = subj["id"]
        prev = conn.execute(
            "SELECT stability, difficulty, reps, lapses FROM fsrs_cards WHERE subject_id = ? AND kp_num = ?",
            (sid, kp_num),
        ).fetchone()
        s0 = prev["stability"] if prev else 0.5
        d0 = prev["difficulty"] if prev else 5.0
        reps0 = prev["reps"] if prev else 0
        lapses0 = prev["lapses"] if prev else 0

        s, d, reps, lapses, interval_days = _schedule_fsrs(s0, d0, reps0, lapses0, req.rating)
        due_ts = now + interval_days * 86400.0
        mastery_level = RATING_TO_MASTERY[req.rating]

        conn.execute(
            """INSERT INTO fsrs_cards (subject_id, kp_num, stability, difficulty, reps, lapses, last_rating, due_ts, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
               ON CONFLICT(subject_id, kp_num) DO UPDATE SET
                 stability = excluded.stability,
                 difficulty = excluded.difficulty,
                 reps = excluded.reps,
                 lapses = excluded.lapses,
                 last_rating = excluded.last_rating,
                 due_ts = excluded.due_ts,
                 updated_at = CURRENT_TIMESTAMP""",
            (sid, kp_num, s, d, reps, lapses, req.rating, due_ts),
        )
        conn.execute(
            """INSERT INTO kp_mastery (subject_id, kp_num, level, updated_at)
               VALUES (?, ?, ?, CURRENT_TIMESTAMP)
               ON CONFLICT(subject_id, kp_num) DO UPDATE SET
                 level = excluded.level,
                 updated_at = CURRENT_TIMESTAMP""",
            (sid, kp_num, mastery_level),
        )
        conn.commit()
    return {
        "kp_num": kp_num,
        "rating": req.rating,
        "stability_days": round(s, 2),
        "difficulty": round(d, 2),
        "reps": reps,
        "lapses": lapses,
        "interval_days": round(interval_days, 2),
        "due_ts": due_ts,
        "mastery_level": mastery_level,
    }
