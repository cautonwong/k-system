#!/usr/bin/env python3
"""Merge per-section *_kp_bank.json files from the STEM studio into a k-system subject bundle.

Usage:
    python3 backend/scripts/merge_kp_banks.py \
        --input-dir /path/to/03_k-system结构化数据 \
        --slug math-linear-algebra-strang \
        --name "线性代数（Strang 第6版）" \
        --docs-dir docs
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_kp_banks(input_dir: Path) -> list[dict[str, Any]]:
    files = sorted(input_dir.rglob("*_kp_bank.json"))
    banks: list[dict[str, Any]] = []
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(data, list):
            banks.extend(data)
        elif isinstance(data, dict):
            banks.append(data)
    return banks


def build_subject_bundle(
    banks: list[dict[str, Any]],
    slug: str,
    name: str,
) -> dict[str, Any]:
    kps: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    sec_problems: dict[str, dict[str, Any]] = {}
    kp_video_map: dict[str, list[int]] = {}
    media_links: dict[str, dict[str, Any]] = {}

    id_remap: dict[str, int] = {}
    next_kp_id = 1
    next_sec_id = 1

    # Pass 1: assign stable integer KP IDs
    for bank in banks:
        book = str(bank.get("book") or name)
        chapter = str(bank.get("chapter") or "第1章")
        section = str(bank.get("section") or f"第{next_sec_id}节")
        sec_id = next_sec_id
        next_sec_id += 1

        sec_ex = []
        for idx, ex in enumerate(bank.get("examples") or [], start=1):
            sec_ex.append({
                "id": str(ex.get("id") or f"例{idx}"),
                "q": str(ex.get("q") or ex.get("question") or ""),
                "sol": str(ex.get("sol") or ex.get("solution") or ""),
            })

        sec_pr = []
        for idx, pr in enumerate(bank.get("exercises") or [], start=1):
            sec_pr.append({
                "g": str(pr.get("g") or pr.get("group") or "习题"),
                "n": str(pr.get("n") or idx),
                "q": str(pr.get("q") or pr.get("question") or ""),
                "ans": str(pr.get("ans") or pr.get("answer") or ""),
                "pitfall": str(pr.get("pitfall") or ""),
            })

        sec_problems[str(sec_id)] = {
            "c": chapter,
            "s": section,
            "t": f"{book} · {section}",
            "p": str(bank.get("pages") or ""),
            "ex": sec_ex,
            "pr": sec_pr,
        }
        if bank.get("media"):
            media_links[str(sec_id)] = bank["media"]

        for kp in bank.get("kps") or []:
            raw_key = str(kp.get("id") or kp.get("title") or f"kp_{next_kp_id}")
            kid = next_kp_id
            next_kp_id += 1
            id_remap[raw_key] = kid
            id_remap[str(kp.get("title") or "")] = kid

            kps.append({
                "id": kid,
                "raw_id": raw_key,
                "title": str(kp.get("title") or f"知识点 {kid}"),
                "type": str(kp.get("type") or "theorem"),
                "chapter": chapter,
                "section": section,
                "book": book,
                "definition": str(kp.get("definition") or kp.get("formula") or ""),
                "intuition": str(kp.get("intuition") or ""),
                "pitfalls": kp.get("pitfalls") or [],
                "raw_prereqs": kp.get("prerequisites") or [],
            })
            kp_video_map[str(kid)] = [sec_id]

    # Pass 2: wire prerequisite edges
    seen_edges: set[tuple[int, int]] = set()
    for kp in kps:
        dst = kp["id"]
        for pre in kp.pop("raw_prereqs", []):
            src = id_remap.get(str(pre))
            if src and src != dst and (src, dst) not in seen_edges:
                seen_edges.add((src, dst))
                edges.append({
                    "source": src,
                    "target": dst,
                    "reason": f"前置依赖：{pre}",
                })

    return {
        "slug": slug,
        "name": name,
        "kp_count": len(kps),
        "edge_count": len(edges),
        "kps": kps,
        "edges": edges,
        "sec_problems": sec_problems,
        "kp_video_map": kp_video_map,
        "media_links": media_links,
    }


def register_in_index(docs_dir: Path, slug: str, name: str, kp_count: int) -> None:
    subjects_dir = docs_dir / "subjects"
    subjects_dir.mkdir(parents=True, exist_ok=True)
    index_path = subjects_dir / "index.json"
    if index_path.exists():
        data = json.loads(index_path.read_text(encoding="utf-8"))
        items = data.get("subjects", data) if isinstance(data, dict) else data
    else:
        items = []

    updated = False
    for item in items:
        if item.get("slug") == slug:
            item["name"] = name
            item["kp_count"] = kp_count
            item["data_url"] = f"subjects/{slug}.json"
            updated = True
            break
    if not updated:
        items.append({
            "slug": slug,
            "name": name,
            "kp_count": kp_count,
            "data_url": f"subjects/{slug}.json",
        })

    out = {"subjects": items} if (index_path.exists() and isinstance(json.loads(index_path.read_text(encoding="utf-8")), dict)) else items
    index_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge *_kp_bank.json files into a k-system subject JSON")
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--docs-dir", default=Path("docs"), type=Path)
    args = parser.parse_args()

    banks = load_kp_banks(args.input_dir)
    bundle = build_subject_bundle(banks, args.slug, args.name)
    out_path = args.docs_dir / "subjects" / f"{args.slug}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    register_in_index(args.docs_dir, args.slug, args.name, bundle["kp_count"])
    print(f"Merged {len(banks)} section bank(s) -> {out_path} ({bundle['kp_count']} KPs, {bundle['edge_count']} edges)")


if __name__ == "__main__":
    main()
