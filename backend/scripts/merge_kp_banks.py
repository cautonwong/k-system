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
        sec_title = str(bank.get("title") or section)
        sec_id = next_sec_id
        next_sec_id += 1

        sec_ex = []
        for idx, ex in enumerate(bank.get("examples") or [], start=1):
            sol = ex.get("sol") or ex.get("solution")
            if not sol and isinstance(ex.get("steps"), list):
                sol = "\n".join(f"{i+1}. {s}" for i, s in enumerate(ex["steps"]))
                if ex.get("ans"):
                    sol += f"\n答：{ex['ans']}"
            item: dict[str, Any] = {
                "id": str(ex.get("id") or f"例{idx}"),
                "q": str(ex.get("q") or ex.get("question") or ""),
                "sol": str(sol or ""),
            }
            for extra in ("source_ref", "first_glance", "steps", "ans", "variant", "rubric", "keyword_vars"):
                if ex.get(extra) is not None:
                    item[extra] = ex[extra]
            sec_ex.append(item)

        sec_pr = []
        for idx, pr in enumerate(bank.get("exercises") or [], start=1):
            item_pr: dict[str, Any] = {
                "g": str(pr.get("g") or pr.get("group") or "习题"),
                "n": str(pr.get("n") or idx),
                "q": str(pr.get("q") or pr.get("question") or ""),
                "ans": str(pr.get("ans") or pr.get("answer") or ""),
                "pitfall": str(pr.get("pitfall") or ""),
            }
            for extra in ("id", "source_ref", "first_glance", "steps", "variant", "rubric", "keyword_vars"):
                if pr.get(extra) is not None:
                    item_pr[extra] = pr[extra]
            sec_pr.append(item_pr)

        sec_problems[str(sec_id)] = {
            "c": chapter,
            "s": section,
            "t": f"{book} · {sec_title}",
            "p": str(bank.get("pages") or bank.get("source_ref") or ""),
            "ex": sec_ex,
            "pr": sec_pr,
        }
        if bank.get("media"):
            media_links[str(sec_id)] = bank["media"]

        for kp in bank.get("kps") or []:
            raw_key = str(kp.get("id") or kp.get("title") or kp.get("name") or f"kp_{next_kp_id}")
            title_val = str(kp.get("title") or kp.get("name") or f"知识点 {next_kp_id}")
            kid = next_kp_id
            next_kp_id += 1
            id_remap[raw_key] = kid
            id_remap[title_val] = kid

            kps.append({
                "id": kid,
                "raw_id": raw_key,
                "title": title_val,
                "type": str(kp.get("type") or "theorem"),
                "vol_label": book,
                "chapter": chapter,
                "section": section,
                "book": book,
                "source_ref": str(kp.get("source_ref") or bank.get("source_ref") or ""),
                "definition": str(kp.get("definition") or kp.get("formula") or kp.get("summary") or ""),
                "summary": str(kp.get("summary") or kp.get("definition") or ""),
                "intuition": str(kp.get("intuition") or ""),
                "pitfalls": kp.get("pitfalls") or [],
                "raw_prereqs": kp.get("prerequisites") or [],
                "edge_reasons": kp.get("edge_reasons") or {},
            })
            kp_video_map[str(kid)] = [sec_id]

    # Pass 2: wire prerequisite edges
    seen_edges: set[tuple[int, int]] = set()
    for kp in kps:
        dst = kp["id"]
        edge_reasons = kp.pop("edge_reasons", {})
        for pre in kp.pop("raw_prereqs", []):
            src = id_remap.get(str(pre))
            if src and src != dst and (src, dst) not in seen_edges:
                seen_edges.add((src, dst))
                reason = edge_reasons.get(str(pre)) or f"前置依赖：{pre}"
                edges.append({
                    "source": src,
                    "target": dst,
                    "reason": str(reason),
                })

    return {
        "slug": slug,
        "name": name,
        "subject": {"slug": slug, "name": name},
        "kp_count": len(kps),
        "node_count": len(kps),
        "edge_count": len(edges),
        "nodes": [{"id": k["id"], "title": k["title"], "type": k["type"], "vol_label": k["vol_label"], "chapter": k["chapter"], "section": k["section"]} for k in kps],
        "kps": kps,
        "edges": edges,
        "sec_problems": sec_problems,
        "kp_video_map": kp_video_map,
        "media_links": media_links,
    }


def register_in_index(
    docs_dir: Path,
    slug: str,
    name: str,
    kp_count: int,
    edge_count: int = 0,
) -> None:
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
            item["node_count"] = kp_count
            item["edge_count"] = edge_count
            item["data_url"] = f"subjects/{slug}.json"
            updated = True
            break
    if not updated:
        items.append({
            "slug": slug,
            "name": name,
            "kp_count": kp_count,
            "node_count": kp_count,
            "edge_count": edge_count,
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
    register_in_index(args.docs_dir, args.slug, args.name, bundle["kp_count"], bundle["edge_count"])
    print(f"Merged {len(banks)} section bank(s) -> {out_path} ({bundle['kp_count']} KPs, {bundle['edge_count']} edges)")


if __name__ == "__main__":
    main()
