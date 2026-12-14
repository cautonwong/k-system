#!/usr/bin/env python3
"""Copyright-safe CLI runner for k-system's 6-stage PDF/EPUB ingestion pipeline.

Designed to run in GitHub Actions (.github/workflows/ingest-book.yml) or locally:
1. Downloads PDF/EPUB from --book-url into a temporary file (never committed to Git),
   or reads --book-file directly.
2. Runs the 6 stages: intake -> kp_extract -> graph_build -> problem_bank -> manim_video -> livebook_overlay.
3. Writes static JSON bundle to docs/subjects/<slug>.json and updates docs/subjects/index.json
   so GitHub Pages can switch to the newly ingested subject immediately.
4. Writes Manim .py + companion .txt narration scripts to data/generated/<slug>/manim/.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import pathlib
import re
import tempfile
import urllib.request
import zipfile
from typing import Any


ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]


def normalize_book_url(url: str) -> str:
    """Convert common Google Drive share URLs into direct download URLs."""
    m = re.search(r"drive\.google\.com/file/d/([A-Za-z0-9_-]+)", url)
    if m:
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    return url


def download_book(url: str, tmp_dir: pathlib.Path) -> pathlib.Path:
    direct_url = normalize_book_url(url.strip())
    req = urllib.request.Request(
        direct_url,
        headers={"User-Agent": "k-system-cloud-ingest/0.1"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        ctype = (resp.headers.get("Content-Type") or "").lower()
        cd = resp.headers.get("Content-Disposition") or ""
        data = resp.read()

    ext = ".pdf"
    if ".epub" in direct_url.lower() or "epub" in ctype or ".epub" in cd.lower():
        ext = ".epub"
    elif data[:4] == b"PK\x03\x04":
        ext = ".epub"
    out = tmp_dir / f"source_book{ext}"
    out.write_bytes(data)
    return out


def extract_sections(book_path: pathlib.Path) -> list[dict[str, str]]:
    suffix = book_path.suffix.lower()
    sections: list[dict[str, str]] = []
    if suffix == ".epub":
        with zipfile.ZipFile(book_path, "r") as zf:
            names = sorted(
                n for n in zf.namelist()
                if n.lower().endswith((".xhtml", ".html", ".htm"))
                and "nav" not in n.lower()
                and "toc" not in n.lower()
            )
            for idx, name in enumerate(names[:60], start=1):
                raw = zf.read(name).decode("utf-8", errors="ignore")
                title_m = re.search(r"<(?:h1|h2|title)[^>]*>(.*?)</(?:h1|h2|title)>", raw, re.I | re.S)
                title = html_lib.unescape(re.sub(r"<[^>]+>", "", title_m.group(1))).strip() if title_m else f"第 {idx} 节"
                text = html_lib.unescape(re.sub(r"<[^>]+>", " ", raw))
                text = re.sub(r"\s+", " ", text).strip()
                if len(text) >= 20:
                    sections.append({"title": title[:80], "text": text[:6000]})
    elif suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(book_path))
        chunk_size = 4
        for start in range(0, min(len(reader.pages), 240), chunk_size):
            end = min(len(reader.pages), start + chunk_size)
            chunk_txt = "\n".join((reader.pages[i].extract_text() or "") for i in range(start, end))
            chunk_txt = re.sub(r"\s+", " ", chunk_txt).strip()
            if len(chunk_txt) < 20:
                continue
            first_line = chunk_txt.split("。")[0][:48].strip() or f"第 {start + 1}-{end} 页"
            sections.append({"title": f"p.{start + 1}-{end} {first_line}", "text": chunk_txt[:6000]})
    else:
        raw = book_path.read_text(encoding="utf-8", errors="ignore")
        paragraphs = [p.strip() for p in re.split(r"\n{2,}", raw) if len(p.strip()) >= 20]
        for idx, para in enumerate(paragraphs[:40], start=1):
            sections.append({"title": para.splitlines()[0][:60], "text": para[:6000]})

    if not sections:
        sections.append({"title": book_path.stem, "text": f"来源文件：{book_path.name}（未检测到可提取文字层，建议先 OCR）"})
    return sections


def call_llm_extract_kps(sec_title: str, sec_text: str) -> list[dict[str, Any]] | None:
    api_key = os.environ.get("LLM_API_KEY", "").strip()
    base_url = os.environ.get("LLM_BASE_URL", "").strip().rstrip("/")
    model_id = os.environ.get("LLM_MODEL_ID", "").strip()
    if not (api_key and base_url and model_id):
        return None

    prompt = (
        "请从以下教材节选中抽取 1-3 个核心知识点，严格输出 JSON 数组，每项包含 "
        '{"title": "知识点名", "role": "axiom|theorem|application", "summary": "80字内核心提炼", '
        '"why_from_prev": "与上一知识点的演绎关系", "example_q": "一道典型例题或自测问答题"}。\n'
        f"章节：{sec_title}\n正文：{sec_text[:2500]}"
    )
    payload = json.dumps({
        "model": model_id,
        "messages": [
            {"role": "system", "content": "你是严谨的学科知识图谱抽取器，只返回合法 JSON 数组。"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }).encode("utf-8")
    endpoint = base_url if base_url.endswith("/chat/completions") else f"{base_url}/chat/completions"
    req = urllib.request.Request(
        endpoint,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "k-system-cloud-ingest/0.1",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        m = re.search(r"\[[\s\S]*\]", content)
        if m:
            parsed = json.loads(m.group(0))
            if isinstance(parsed, list) and parsed:
                return parsed[:3]
    except Exception:
        return None
    return None


def run_pipeline(
    book_path: pathlib.Path,
    slug: str,
    name: str,
    docs_subjects_dir: pathlib.Path,
    manim_out_dir: pathlib.Path,
) -> dict[str, Any]:
    # Stage 1: Intake
    sections = extract_sections(book_path)

    # Stage 2-4: KP Extract + DAG Graph + Problems
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    problems: list[dict[str, Any]] = []
    kp_id = 0
    for s_idx, sec in enumerate(sections[:30], start=1):
        extracted = call_llm_extract_kps(sec["title"], sec["text"])
        if not extracted:
            snippet = sec["text"][:260]
            extracted = [{
                "title": sec["title"][:42] or f"核心概念 {s_idx}",
                "role": "axiom" if s_idx == 1 else ("application" if s_idx % 4 == 0 else "theorem"),
                "summary": snippet,
                "why_from_prev": f"由上一节自然推演引入《{sec['title'][:24]}》",
                "example_q": f"请用自己的话说明「{sec['title'][:28]}」的核心机制与适用边界。",
            }]
        for item in extracted:
            kp_id += 1
            nodes.append({
                "id": kp_id,
                "title": str(item.get("title") or f"KP {kp_id}")[:64],
                "vol_num": 1,
                "vol_label": "第一册",
                "chapter": sec["title"][:48],
                "role": item.get("role", "theorem"),
                "depth": kp_id - 1,
                "summary": str(item.get("summary") or sec["text"][:240]),
            })
            if kp_id > 1:
                edges.append({
                    "source": kp_id - 1,
                    "target": kp_id,
                    "why_reason": str(item.get("why_from_prev") or "逻辑递进推演"),
                    "is_cross_volume": 0,
                })
            q = str(item.get("example_q") or "").strip()
            if q:
                problems.append({
                    "kp_id": kp_id,
                    "kind": "example",
                    "question": q,
                })

    # Stage 5: Generate Manim .py + companion .txt narration sidecars (first 8 sections)
    manim_out_dir.mkdir(parents=True, exist_ok=True)
    manim_scenes: list[str] = []
    for idx, node in enumerate(nodes[:8], start=1):
        py_file = manim_out_dir / f"sec_{idx:03d}.py"
        txt_file = manim_out_dir / f"sec_{idx:03d}.txt"
        safe_title = node["title"].replace('"', "'")
        safe_sum = node["summary"][:90].replace('"', "'").replace("\n", " ")
        py_code = f'''"""Auto-generated k-system Manim scene for {slug} KP {node["id"]}."""
from manim import DOWN, UP, WHITE, YELLOW_C, FadeIn, FadeOut, Scene, Text, Write


class {re.sub(r"[^A-Za-z0-9]", "", slug.title()) or "Book"}KP{node["id"]:03d}(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0F172A"
        title = Text("KP {node["id"]} · {safe_title}", font="Noto Sans CJK SC", font_size=34, color=WHITE).to_edge(UP, buff=0.6)
        body = Text("{safe_sum}", font="Noto Sans CJK SC", font_size=24, color=YELLOW_C).next_to(title, DOWN, buff=0.7)
        self.play(FadeIn(title), run_time=1.0)
        self.play(Write(body), run_time=2.0)
        self.wait(2.5)
        self.play(FadeOut(title, body), run_time=0.6)
'''
        py_file.write_text(py_code, encoding="utf-8")
        txt_file.write_text(
            f"欢迎来到 {name} 微课，第 {node['id']} 个知识点：{safe_title}。核心要点是：{safe_sum}。",
            encoding="utf-8",
        )
        manim_scenes.append(py_file.relative_to(ROOT_DIR).as_posix() if ROOT_DIR in py_file.parents else str(py_file))

    # Stage 6: Livebook manifest + static subject JSON for GitHub Pages
    livebook_manifest = [
        {"kp_id": n["id"], "page_num": n["id"], "lesson_slug": f"{slug}-kp{n['id']}"}
        for n in nodes[:20]
    ]
    bundle = {
        "subject": {
            "slug": slug,
            "name": name,
            "description": f"由 k-system 6 阶段流水线自动提取（{len(nodes)} 知识点 · {len(edges)} 演绎边）",
            "node_count": len(nodes),
            "edge_count": len(edges),
            "problem_count": len(problems),
        },
        "nodes": nodes,
        "edges": edges,
        "problems": problems,
        "manim_scenes": manim_scenes,
        "livebook_manifest": livebook_manifest,
    }

    docs_subjects_dir.mkdir(parents=True, exist_ok=True)
    bundle_path = docs_subjects_dir / f"{slug}.json"
    bundle_path.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")

    # Update docs/subjects/index.json idempotently
    index_path = docs_subjects_dir / "index.json"
    catalog: list[dict[str, Any]] = []
    if index_path.is_file():
        try:
            catalog = json.loads(index_path.read_text(encoding="utf-8"))
        except Exception:
            catalog = []
    if not any(c.get("slug") == "math-1981-exp" for c in catalog):
        catalog.insert(0, {
            "slug": "math-1981-exp",
            "name": "数学·实验教材 (1981)",
            "node_count": 311,
            "edge_count": 645,
            "builtin": True,
        })
    entry = {
        "slug": slug,
        "name": name,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "bundle_url": f"subjects/{slug}.json",
        "builtin": False,
    }
    catalog = [c for c in catalog if c.get("slug") != slug] + [entry]
    index_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "slug": slug,
        "name": name,
        "sections": len(sections),
        "nodes": len(nodes),
        "edges": len(edges),
        "problems": len(problems),
        "manim_scenes": len(manim_scenes),
        "bundle_path": str(bundle_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="k-system 6-stage cloud PDF/EPUB ingest runner")
    parser.add_argument("--book-url", default="", help="Temporary PDF/EPUB download URL (not saved to Git)")
    parser.add_argument("--book-file", default="", help="Local PDF/EPUB path")
    parser.add_argument("--subject-slug", required=True, help="URL-safe subject slug, e.g. physics-mech")
    parser.add_argument("--subject-name", required=True, help="Display name, e.g. 大学物理·力学")
    parser.add_argument("--out-docs-dir", default=str(ROOT_DIR / "docs" / "subjects"))
    parser.add_argument("--out-manim-dir", default="")
    args = parser.parse_args()

    slug = re.sub(r"[^a-z0-9_-]", "-", args.subject_slug.lower()).strip("-") or "custom-book"
    manim_dir = pathlib.Path(args.out_manim_dir) if args.out_manim_dir else (ROOT_DIR / "data" / "generated" / slug / "manim")

    with tempfile.TemporaryDirectory(prefix="ksys_ingest_") as tmp:
        if args.book_url:
            book_path = download_book(args.book_url, pathlib.Path(tmp))
        elif args.book_file:
            book_path = pathlib.Path(args.book_file).resolve()
            if not book_path.is_file():
                raise SystemExit(f"Book file not found: {book_path}")
        else:
            raise SystemExit("Either --book-url or --book-file is required.")

        summary = run_pipeline(
            book_path=book_path,
            slug=slug,
            name=args.subject_name.strip() or slug,
            docs_subjects_dir=pathlib.Path(args.out_docs_dir),
            manim_out_dir=manim_dir,
        )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
