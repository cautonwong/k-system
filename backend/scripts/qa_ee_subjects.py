#!/usr/bin/env python3
"""Automated QA Gate for k-system EE/Signals/Control subject packs."""
from __future__ import annotations

import collections
import json
import py_compile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SLUGS = [
    "ee-circuits-analog",
    "ee-digital-hardware",
    "ee-signals-dsp",
    "ee-control-power",
]


def check_dag(nodes: list[dict], edges: list[dict], slug: str) -> None:
    node_ids = {n["id"] for n in nodes}
    indeg = {nid: 0 for nid in node_ids}
    adj: dict[int, list[int]] = {nid: [] for nid in node_ids}
    for e in edges:
        s, t = e["source"], e["target"]
        assert s in node_ids and t in node_ids, f"{slug}: dangling edge {s}->{t}"
        assert s != t, f"{slug}: self-loop on {s}"
        adj[s].append(t)
        indeg[t] += 1

    q = collections.deque([nid for nid, d in indeg.items() if d == 0])
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    assert visited == len(node_ids), f"{slug}: cycle detected ({visited}/{len(node_ids)} visited)"


def main() -> None:
    idx_path = ROOT / "docs" / "subjects" / "index.json"
    idx_data = json.loads(idx_path.read_text(encoding="utf-8"))
    idx_by_slug = {item["slug"]: item for item in idx_data}

    total_kps = total_edges = total_ex = total_hw = 0
    for slug in SLUGS:
        bundle_path = ROOT / "docs" / "subjects" / f"{slug}.json"
        assert bundle_path.exists(), f"Missing {bundle_path}"
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))

        # Check index registration & frontend compatibility
        assert slug in idx_by_slug, f"{slug} not in index.json"
        entry = idx_by_slug[slug]
        assert entry["node_count"] == bundle["kp_count"] == len(bundle["nodes"]) == len(bundle["kps"])
        assert entry["edge_count"] == bundle["edge_count"] == len(bundle["edges"])
        assert bundle["subject"]["slug"] == slug

        # Check DAG acyclicity
        check_dag(bundle["nodes"], bundle["edges"], slug)

        # Check all KPs have non-empty definition & intuition
        for kp in bundle["kps"]:
            assert kp.get("title"), f"{slug}: empty title"
            assert kp.get("definition"), f"{slug}: empty definition on {kp['title']}"
            assert kp.get("intuition"), f"{slug}: empty intuition on {kp['title']}"

        ex_cnt = sum(len(s.get("ex") or []) for s in bundle["sec_problems"].values())
        hw_cnt = sum(len(s.get("pr") or []) for s in bundle["sec_problems"].values())
        assert ex_cnt > 0 and hw_cnt > 0, f"{slug}: missing examples/exercises"

        # Check Manim scripts compile
        manim_files = list((ROOT / "data" / "generated" / slug / "manim").glob("*.py"))
        assert manim_files, f"{slug}: no manim scripts"
        for mf in manim_files:
            py_compile.compile(str(mf), doraise=True)

        total_kps += len(bundle["kps"])
        total_edges += len(bundle["edges"])
        total_ex += ex_cnt
        total_hw += hw_cnt
        print(f"[PASS] {slug}: {len(bundle['kps'])} KPs, {len(bundle['edges'])} edges, {ex_cnt} examples, {hw_cnt} exercises, {len(manim_files)} Manim")

    livebook = ROOT / "docs" / "livebooks" / "ee-lab-workbench.html"
    assert livebook.exists() and livebook.stat().st_size > 4000, "Missing livebook workbench"
    print(f"\nALL QA GATES PASSED! Total: {total_kps} KPs, {total_edges} edges, {total_ex} examples, {total_hw} exercises, 4 Manim scenes, 1 4-in-1 Livebook.")


if __name__ == "__main__":
    main()
