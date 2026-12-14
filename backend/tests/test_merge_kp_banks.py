import json
from pathlib import Path

from scripts.merge_kp_banks import build_subject_bundle, load_kp_banks, register_in_index


def test_merge_kp_banks_roundtrip(tmp_path: Path):
    in_dir = tmp_path / "banks"
    in_dir.mkdir()
    sample = {
        "subject": "数学",
        "book": "线性代数原书第6版",
        "chapter": "第1章 向量简介",
        "section": "1.1 向量与线性组合",
        "kps": [
            {
                "id": "LA-1.1-1",
                "title": "向量的线性组合",
                "type": "axiom",
                "definition": "cv + dw",
                "prerequisites": [],
            },
            {
                "id": "LA-1.1-2",
                "title": "列空间直觉",
                "type": "theorem",
                "definition": "所有线性组合构成的集合",
                "prerequisites": ["LA-1.1-1"],
            },
        ],
        "examples": [{"id": "例1", "q": "求 2v + 3w", "sol": "按分量相加"}],
        "exercises": [{"g": "习题1.1", "n": 1, "q": "画出 v+w", "ans": "平行四边形法则"}],
        "media": {"video_url": "https://drive.google.com/example"},
    }
    (in_dir / "1.1_kp_bank.json").write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")

    banks = load_kp_banks(in_dir)
    assert len(banks) == 1
    bundle = build_subject_bundle(banks, "math-la-strang", "线性代数（Strang 第6版）")
    assert bundle["kp_count"] == 2
    assert bundle["edge_count"] == 1
    assert bundle["edges"][0]["source"] == 1
    assert bundle["edges"][0]["target"] == 2
    assert len(bundle["sec_problems"]["1"]["ex"]) == 1
    assert len(bundle["sec_problems"]["1"]["pr"]) == 1

    docs_dir = tmp_path / "docs"
    register_in_index(docs_dir, "math-la-strang", "线性代数（Strang 第6版）", 2)
    idx = json.loads((docs_dir / "subjects" / "index.json").read_text(encoding="utf-8"))
    assert any(item["slug"] == "math-la-strang" and item["kp_count"] == 2 for item in idx)
