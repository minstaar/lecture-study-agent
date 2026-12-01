"""Build the reference (gold) transcript and slide text for each evaluation lecture.

Outputs (in data/work/ocw-6.0001/lecNN/, not committed: derived from CC BY-NC-SA material):
  reference.json  human captions as timed cues (preamble and speaker labels removed)
  slides.json     per-slide text with ligature repair
  label_view.md   captions grouped into ~20 s blocks next to slide titles, used to
                  draft the slide-alignment labels in data/gold/
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from lsa.slides import load_slides
from lsa.vtt import parse_vtt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ocw-6.0001"
WORK = ROOT / "data" / "work" / "ocw-6.0001"


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def label_view(cues, slides, block: float = 20.0) -> str:
    out = ["# Slides", ""]
    for s in slides:
        first = s.text.split("\n")
        out.append(f"- p{s.number}: {' | '.join(first[:4])[:160]}")
    out += ["", "# Captions", ""]
    cur, start = [], None
    for c in cues:
        if start is None:
            start = c.start
        cur.append(c.text)
        if c.end - start >= block:
            out.append(f"[{mmss(start)}] {' '.join(cur)}")
            cur, start = [], None
    if cur:
        out.append(f"[{mmss(start)}] {' '.join(cur)}")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lectures", type=int, nargs="+", default=[1, 6, 10])
    args = ap.parse_args()
    for lec in args.lectures:
        src = RAW / f"lec{lec:02d}"
        dst = WORK / f"lec{lec:02d}"
        dst.mkdir(parents=True, exist_ok=True)
        cues = parse_vtt(src / "captions.vtt")
        slides = load_slides(src / "slides.pdf")
        (dst / "reference.json").write_text(
            json.dumps([c.to_dict() for c in cues], ensure_ascii=False, indent=1), encoding="utf-8")
        (dst / "slides.json").write_text(
            json.dumps([s.to_dict() for s in slides], ensure_ascii=False, indent=1), encoding="utf-8")
        (dst / "label_view.md").write_text(label_view(cues, slides), encoding="utf-8")
        words = sum(len(c.text.split()) for c in cues)
        print(f"lec{lec:02d}: {len(cues)} cues, {words} words, {mmss(cues[-1].end)} long, {len(slides)} slides")


if __name__ == "__main__":
    main()
