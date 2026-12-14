from __future__ import annotations

import json
import pathlib
from typing import Any

from .db import get_conn, init_db

SUBJECT_SLUG = "math-1981-exp"
SUBJECT_NAME = "中学数学实验教材（1981原版·311知识点）"
SUBJECT_DESC = (
    "阶段 1 种子学科：1981 年版《中学数学实验教材》（7 册 45 章 161 节），"
    "包含 311 个连续知识点、645 条公理演绎边、3,510 道原书例题习题及 161 节 1080p Manim 精讲视频。"
)


def seed_math_v1(seed_dir: pathlib.Path | None = None) -> dict[str, int]:
    init_db()
    if seed_dir is None:
        seed_dir = pathlib.Path(__file__).resolve().parents[2] / "data" / "seed" / "math_1981_exp"

    graph_data: list[dict[str, Any]] = json.loads((seed_dir / "kp311_graph.json").read_text(encoding="utf-8"))
    content_data: dict[str, Any] = json.loads((seed_dir / "kp311_content.json").read_text(encoding="utf-8"))
    problems_data: dict[str, Any] = json.loads((seed_dir / "sec161_problems_full.json").read_text(encoding="utf-8"))
    videos_data: dict[str, Any] = json.loads((seed_dir / "kp311_videos.json").read_text(encoding="utf-8"))
    edge_why: dict[str, str] = json.loads((seed_dir / "edge_why.json").read_text(encoding="utf-8"))

    bodies: dict[str, str] = content_data.get("bodies", {})
    sections: list[dict[str, Any]] = videos_data.get("sections", [])
    kp_map: dict[str, list[int]] = videos_data.get("kp_map", {})

    with get_conn() as conn:
        row = conn.execute("SELECT id FROM subjects WHERE slug = ?", (SUBJECT_SLUG,)).fetchone()
        if row:
            subject_id = row["id"]
            # Already seeded? Verify counts
            n_cnt = conn.execute("SELECT COUNT(*) FROM k_nodes WHERE subject_id = ?", (subject_id,)).fetchone()[0]
            if n_cnt == len(graph_data):
                return {
                    "nodes": n_cnt,
                    "edges": conn.execute("SELECT COUNT(*) FROM k_edges WHERE subject_id = ?", (subject_id,)).fetchone()[0],
                    "sections": conn.execute("SELECT COUNT(*) FROM k_sections WHERE subject_id = ?", (subject_id,)).fetchone()[0],
                    "problems": conn.execute("SELECT COUNT(*) FROM k_problems WHERE subject_id = ?", (subject_id,)).fetchone()[0],
                }
        else:
            cur = conn.execute(
                "INSERT INTO subjects (slug, name, description, source_meta_json) VALUES (?, ?, ?, ?)",
                (SUBJECT_SLUG, SUBJECT_NAME, SUBJECT_DESC, json.dumps({"volumes": 7, "chapters": 45, "sections": 161})),
            )
            subject_id = cur.lastrowid

        vol_by_kp = {int(n["id"]): int(n["v"]) for n in graph_data}

        # Insert nodes
        for n in graph_data:
            kp_num = int(n["id"])
            conn.execute(
                """INSERT OR REPLACE INTO k_nodes
                (subject_id, kp_num, title, vol_num, vol_label, vol_name, turn_label, chapter, role, track, depth, content_html)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    subject_id,
                    kp_num,
                    n["t"],
                    int(n["v"]),
                    n.get("vn", ""),
                    n.get("vname", ""),
                    n.get("turn", ""),
                    n.get("ch", ""),
                    n.get("r", "theorem"),
                    int(n.get("tr", 0)),
                    int(n.get("d", 0)),
                    bodies.get(str(kp_num), ""),
                ),
            )

        # Insert edges
        edge_count = 0
        for n in graph_data:
            v_id = int(n["id"])
            for u_id in n.get("p", []):
                u_int = int(u_id)
                is_cross = 1 if vol_by_kp.get(u_int) != vol_by_kp.get(v_id) else 0
                why = edge_why.get(f"{u_int}->{v_id}", "由前置命题直接推演导出。")
                conn.execute(
                    """INSERT OR REPLACE INTO k_edges
                    (subject_id, source_kp, target_kp, why_reason, is_cross_volume)
                    VALUES (?, ?, ?, ?, ?)""",
                    (subject_id, u_int, v_id, why, is_cross),
                )
                edge_count += 1

        # Insert sections & Manim videos
        for s in sections:
            conn.execute(
                """INSERT OR REPLACE INTO k_sections
                (subject_id, sec_idx, vol_num, ch_num, ch_name, sec_num, title, pages, duration, summary, folder_url, videos_json, srt_url, py_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    subject_id,
                    int(s["idx"]),
                    int(s.get("vol", 1)),
                    int(s.get("ch_num", 1)),
                    s.get("ch_name", ""),
                    int(s.get("sec_num", 1)),
                    s.get("title", ""),
                    s.get("pages", ""),
                    s.get("duration", ""),
                    s.get("summary", ""),
                    s.get("folder_url", ""),
                    json.dumps(s.get("videos", []), ensure_ascii=False),
                    s.get("srt_url", ""),
                    s.get("py_url", ""),
                ),
            )

        # Insert kp -> section mappings
        for kp_str, sec_list in kp_map.items():
            for sec_idx in sec_list:
                conn.execute(
                    "INSERT OR IGNORE INTO k_node_sections (subject_id, kp_num, sec_idx) VALUES (?, ?, ?)",
                    (subject_id, int(kp_str), int(sec_idx)),
                )

        # Insert problems (clear first for idempotency)
        conn.execute("DELETE FROM k_problems WHERE subject_id = ?", (subject_id,))
        prob_count = 0
        for sec_str, sec_obj in problems_data.items():
            sec_idx = int(sec_str)
            for ex in sec_obj.get("examples", []):
                conn.execute(
                    "INSERT INTO k_problems (subject_id, sec_idx, kind, label, grp, question, solution) VALUES (?, ?, 'example', ?, '', ?, ?)",
                    (subject_id, sec_idx, ex.get("id", ""), ex.get("q", ""), ex.get("sol", "")),
                )
                prob_count += 1
            for pr in sec_obj.get("exercises", []):
                conn.execute(
                    "INSERT INTO k_problems (subject_id, sec_idx, kind, label, grp, question, solution) VALUES (?, ?, 'exercise', ?, ?, ?, '')",
                    (subject_id, sec_idx, str(pr.get("num", "")), pr.get("grp", "习题"), pr.get("q", "")),
                )
                prob_count += 1

        conn.commit()
        return {
            "nodes": len(graph_data),
            "edges": edge_count,
            "sections": len(sections),
            "problems": prob_count,
        }


if __name__ == "__main__":
    stats = seed_math_v1()
    print(f"[k-system] Seeded {SUBJECT_SLUG}: {stats}")
