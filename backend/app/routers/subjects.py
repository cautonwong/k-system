from __future__ import annotations

import json
from fastapi import APIRouter, HTTPException

from ..db import get_conn

router = APIRouter(prefix="/api", tags=["subjects"])


@router.get("/subjects")
def list_subjects() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT s.id, s.slug, s.name, s.description, s.source_meta_json,
                      (SELECT COUNT(*) FROM k_nodes WHERE subject_id = s.id) AS node_count,
                      (SELECT COUNT(*) FROM k_edges WHERE subject_id = s.id) AS edge_count,
                      (SELECT COUNT(*) FROM k_problems WHERE subject_id = s.id) AS problem_count,
                      (SELECT COUNT(*) FROM k_sections WHERE subject_id = s.id) AS video_section_count
               FROM subjects s ORDER BY s.id"""
        ).fetchall()
    return [dict(r) for r in rows]


@router.get("/subjects/{slug}/graph")
def get_subject_graph(slug: str) -> dict:
    with get_conn() as conn:
        subj = conn.execute("SELECT * FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail=f"Subject not found: {slug}")
        sid = subj["id"]
        nodes = [
            dict(r)
            for r in conn.execute(
                "SELECT kp_num AS id, title, vol_num, vol_label, vol_name, turn_label, chapter, role, track, depth FROM k_nodes WHERE subject_id = ? ORDER BY kp_num",
                (sid,),
            ).fetchall()
        ]
        edges = [
            dict(r)
            for r in conn.execute(
                "SELECT source_kp AS source, target_kp AS target, why_reason, is_cross_volume FROM k_edges WHERE subject_id = ?",
                (sid,),
            ).fetchall()
        ]
    return {"subject": dict(subj), "nodes": nodes, "edges": edges}


@router.get("/subjects/{slug}/nodes/{kp_num}")
def get_node_detail(slug: str, kp_num: int) -> dict:
    with get_conn() as conn:
        subj = conn.execute("SELECT id, slug, name FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail=f"Subject not found: {slug}")
        sid = subj["id"]
        node = conn.execute(
            "SELECT * FROM k_nodes WHERE subject_id = ? AND kp_num = ?", (sid, kp_num)
        ).fetchone()
        if not node:
            raise HTTPException(status_code=404, detail=f"KP {kp_num} not found in {slug}")

        upstream = [
            dict(r)
            for r in conn.execute(
                """SELECT e.source_kp AS id, n.title, e.why_reason, e.is_cross_volume
                   FROM k_edges e JOIN k_nodes n ON n.subject_id = e.subject_id AND n.kp_num = e.source_kp
                   WHERE e.subject_id = ? AND e.target_kp = ? ORDER BY e.source_kp""",
                (sid, kp_num),
            ).fetchall()
        ]
        downstream = [
            dict(r)
            for r in conn.execute(
                """SELECT e.target_kp AS id, n.title, e.why_reason, e.is_cross_volume
                   FROM k_edges e JOIN k_nodes n ON n.subject_id = e.subject_id AND n.kp_num = e.target_kp
                   WHERE e.subject_id = ? AND e.source_kp = ? ORDER BY e.target_kp""",
                (sid, kp_num),
            ).fetchall()
        ]
        sec_rows = conn.execute(
            """SELECT s.* FROM k_sections s
               JOIN k_node_sections m ON m.subject_id = s.subject_id AND m.sec_idx = s.sec_idx
               WHERE m.subject_id = ? AND m.kp_num = ? ORDER BY s.sec_idx""",
            (sid, kp_num),
        ).fetchall()
        sections = []
        sec_ids = []
        for s in sec_rows:
            d = dict(s)
            d["videos"] = json.loads(d.pop("videos_json", "[]"))
            sections.append(d)
            sec_ids.append(s["sec_idx"])

        problems = []
        if sec_ids:
            placeholders = ",".join("?" for _ in sec_ids)
            prob_rows = conn.execute(
                f"SELECT id, sec_idx, kind, label, grp, question, solution FROM k_problems WHERE subject_id = ? AND sec_idx IN ({placeholders}) ORDER BY kind, id",
                [sid, *sec_ids],
            ).fetchall()
            problems = [dict(r) for r in prob_rows]

    return {
        "subject": dict(subj),
        "node": dict(node),
        "upstream": upstream,
        "downstream": downstream,
        "sections": sections,
        "problems": problems,
    }
