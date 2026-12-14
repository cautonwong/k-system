from __future__ import annotations

import io
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from docx import Document
from docx.shared import Pt

from ..db import get_conn

router = APIRouter(prefix="/api/exams", tags=["exams"])


class ExamExportRequest(BaseModel):
    subject_slug: str = "math-1981-exp"
    title: str = "《中学数学实验教材》专项测试卷"
    kp_nums: list[int] = Field(..., min_length=1)
    max_examples: int = Field(default=3, ge=0, le=30)
    max_exercises: int = Field(default=8, ge=0, le=50)
    include_solutions: bool = False


@router.post("/export-docx")
def export_exam_docx(req: ExamExportRequest) -> StreamingResponse:
    with get_conn() as conn:
        subj = conn.execute("SELECT id, name FROM subjects WHERE slug = ?", (req.subject_slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail=f"Subject not found: {req.subject_slug}")
        sid = subj["id"]
        kp_ph = ",".join("?" for _ in req.kp_nums)
        kp_rows = conn.execute(
            f"SELECT kp_num, title, vol_label FROM k_nodes WHERE subject_id = ? AND kp_num IN ({kp_ph}) ORDER BY kp_num",
            [sid, *req.kp_nums],
        ).fetchall()
        sec_rows = conn.execute(
            f"SELECT DISTINCT sec_idx FROM k_node_sections WHERE subject_id = ? AND kp_num IN ({kp_ph}) ORDER BY sec_idx",
            [sid, *req.kp_nums],
        ).fetchall()
        sec_ids = [r["sec_idx"] for r in sec_rows]
        examples, exercises = [], []
        if sec_ids:
            sec_ph = ",".join("?" for _ in sec_ids)
            if req.max_examples > 0:
                examples = conn.execute(
                    f"SELECT label, question, solution FROM k_problems WHERE subject_id = ? AND sec_idx IN ({sec_ph}) AND kind = 'example' ORDER BY id LIMIT ?",
                    [sid, *sec_ids, req.max_examples],
                ).fetchall()
            if req.max_exercises > 0:
                exercises = conn.execute(
                    f"SELECT grp, label, question FROM k_problems WHERE subject_id = ? AND sec_idx IN ({sec_ph}) AND kind = 'exercise' ORDER BY id LIMIT ?",
                    [sid, *sec_ids, req.max_exercises],
                ).fetchall()

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "JetBrains Mono"
    style.font.size = Pt(10.5)

    doc.add_heading(req.title, level=0)
    kp_summary = "、".join(f"KP {r['kp_num']} {r['title']}" for r in kp_rows)
    doc.add_paragraph(f"学科：{subj['name']}")
    doc.add_paragraph(f"考察知识点：{kp_summary or '未指定'}")
    doc.add_paragraph("姓名：______________   班级：______________   得分：______________")

    if examples:
        doc.add_heading("一、典型例题精练", level=1)
        for idx, ex in enumerate(examples, 1):
            doc.add_paragraph(f"{idx}. [{ex['label']}] {ex['question']}")
            if req.include_solutions and ex["solution"]:
                p = doc.add_paragraph(f"【参考思路】{ex['solution']}")
                p.paragraph_format.left_indent = Pt(18)

    if exercises:
        doc.add_heading("二、原书习题检测", level=1)
        for idx, pr in enumerate(exercises, 1):
            doc.add_paragraph(f"{idx}. [{pr['grp']}] {pr['question']}")

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    filename = "k-system-exam.docx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
