#!/usr/bin/env python3
"""PDF Intake & Figure/BBox Extractor for edu-live-studio.

Extracts TOC, page summaries, and figure caption bounding boxes from any
textbook or technical PDF into a JSON manifest usable by Livebook or
standalone interactive lesson builders.

Usage:
    python3 pdf_intake.py <input.pdf> --out /tmp/intake_manifest.json [--pages 1-20]
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print(
        "ERROR: PyMuPDF (fitz) is not installed. Ask the user before running: pip install pymupdf",
        file=sys.stderr,
    )
    sys.exit(2)


CAPTION_RE = re.compile(
    r"^(?:图\s*[\d.\-]+\b|Figure\s+[\d.\-]+|Fig\.\s*[\d.\-]+)",
    re.IGNORECASE,
)


def parse_page_range(spec: str, total: int) -> list[int]:
    if not spec:
        return list(range(total))
    pages = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            start = max(1, int(a))
            end = min(total, int(b))
            pages.update(range(start - 1, end))
        else:
            p = int(part)
            if 1 <= p <= total:
                pages.add(p - 1)
    return sorted(pages)


def extract_figures(page) -> list[dict]:
    """Detect figure captions and approximate enclosing image/drawing regions."""
    w, h = page.rect.width, page.rect.height
    blocks = page.get_text("blocks")
    images = page.get_image_info(xrefs=False)
    figures = []

    for b in blocks:
        x0, y0, x1, y1, text = b[0], b[1], b[2], b[3], (b[4] or "").strip()
        first_line = text.splitlines()[0].strip() if text else ""
        if not CAPTION_RE.match(first_line):
            continue

        # Look for an image block directly above the caption
        best_bbox = [x0, max(0.0, y0 - h * 0.28), x1, y1]
        for img in images:
            ix0, iy0, ix1, iy1 = img["bbox"]
            if iy1 <= y0 + 15 and (y0 - iy1) < h * 0.15:
                overlap_x = min(x1, ix1) - max(x0, ix0)
                if overlap_x > -40:
                    best_bbox = [
                        min(x0, ix0),
                        min(y0, iy0),
                        max(x1, ix1),
                        max(y1, iy1),
                    ]
                    break

        figures.append(
            {
                "caption": first_line[:160],
                "bbox_pt": [round(v, 1) for v in best_bbox],
                "bbox_norm": [
                    round(best_bbox[0] / w, 4),
                    round(best_bbox[1] / h, 4),
                    round(best_bbox[2] / w, 4),
                    round(best_bbox[3] / h, 4),
                ],
            }
        )
    return figures


def main():
    parser = argparse.ArgumentParser(description="Extract textbook PDF structure and figure bboxes.")
    parser.add_argument("pdf", help="Path to input PDF")
    parser.add_argument("--out", default="/tmp/intake_manifest.json", help="Output JSON manifest path")
    parser.add_argument("--pages", default="", help="Optional 1-indexed page range, e.g. '1-15,20'")
    args = parser.parse_args()

    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.exists():
        print(f"ERROR: File not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    doc = fitz.open(str(pdf_path))
    toc = [{"level": lvl, "title": title, "page": page} for lvl, title, page in doc.get_toc()]
    page_indices = parse_page_range(args.pages, len(doc))

    pages_out = []
    total_figures = 0
    for idx in page_indices:
        page = doc[idx]
        text = page.get_text("text").strip()
        figs = extract_figures(page)
        total_figures += len(figs)
        pages_out.append(
            {
                "page": idx + 1,
                "width_pt": round(page.rect.width, 1),
                "height_pt": round(page.rect.height, 1),
                "char_count": len(text),
                "preview": re.sub(r"\s+", " ", text)[:240],
                "figures": figs,
            }
        )

    manifest = {
        "source_pdf": str(pdf_path),
        "total_pages": len(doc),
        "scanned_pages": len(page_indices),
        "toc": toc[:200],
        "total_figures_detected": total_figures,
        "pages": pages_out,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"OK: Extracted {len(page_indices)}/{len(doc)} pages, "
        f"{len(toc)} TOC entries, {total_figures} figures -> {out_path}"
    )


if __name__ == "__main__":
    main()
