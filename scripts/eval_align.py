"""Measure slide alignment on the OCW lectures against the gold labels.

Input to the aligner is the Whisper large-v3 transcript (what the pipeline really has),
not the human captions. A chunk counts as correct when the slide it gets is one of the
gold slides at the chunk's midpoint. Compares similarity-only retrieval with the
monotonic path. Writes docs/results/align.md.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from lsa.align import align, make_chunks, similarity
from lsa.gold import load, slide_at
from lsa.slides import load_slides
from lsa.vtt import parse_vtt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ocw-6.0001"
WORK = ROOT / "data" / "work" / "ocw-6.0001"
GOLD = ROOT / "data" / "gold" / "ocw-6.0001"


def main() -> None:
    rows = []
    tot = {"n": 0, "ret": 0, "path": 0, "near": 0}
    for lec_dir in sorted(GOLD.iterdir()):
        name = lec_dir.name
        slides = load_slides(RAW / name / "slides.pdf")
        segs = load(lec_dir / "alignment.json", parse_vtt(RAW / name / "captions.vtt"))
        stt = json.loads((WORK / name / "stt" / "large-v3__none.json").read_text(encoding="utf-8"))["segments"]
        chunks = [c for c in make_chunks(stt) if segs[0].start <= (c.start + c.end) / 2 < segs[-1].end]
        sim = similarity(chunks, slides)
        path = align(chunks, slides)
        n = ret = ok = near = 0
        for i, c in enumerate(chunks):
            gold = slide_at(segs, (c.start + c.end) / 2)
            if not gold:
                continue
            n += 1
            ret += slides[int(np.argmax(sim[i]))].number in gold
            ok += path[i].slide in gold
            near += min(abs(path[i].slide - g) for g in gold) <= 1
        rows.append((name, n, ret / n, ok / n, near / n))
        tot["n"] += n
        tot["ret"] += ret
        tot["path"] += ok
        tot["near"] += near
        print(f"{name}: chunks {n}  retrieval-only {ret / n:.1%}  path {ok / n:.1%}  path±1 {near / n:.1%}")
    lines = ["# 슬라이드 정렬 정확도 (OCW 3개 강의)", "",
             "MIT OCW 강의 3편의 Whisper large-v3 전사를 약 20초씩 나누고, 각 구간이 어느 슬라이드에 해당하는지 맞혔습니다. 기준은 [정렬 라벨](../data.md#슬라이드-정렬에-쓴-정답)입니다. Claude가 만든 초안을 화면에 슬라이드가 보이는 영상 프레임과 대조해 확인했고, 카메라만 비친 구간은 초안 그대로입니다.", "",
             "| 강의 | 구간 수 | 구간별 유사도만 | 진행 순서를 반영한 정렬 | 앞뒤 한 장 허용 |", "|---|---|---|---|---|"]
    for name, n, a, b, c in rows:
        lines.append(f"| {name} | {n} | {a:.1%} | {b:.1%} | {c:.1%} |")
    n = tot["n"]
    lines.append(f"| **합계** | {n} | {tot['ret'] / n:.1%} | **{tot['path'] / n:.1%}** | {tot['near'] / n:.1%} |")
    out = ROOT / "docs" / "results" / "align.md"
    # Rewrite the table only; notes written below it by hand (after the first blank line following the table) stay.
    old = out.read_text(encoding="utf-8").split("\n") if out.exists() else []
    end = next((i for i, l in enumerate(old) if l.startswith("| **합계**")), None)
    notes = old[end + 1:] if end is not None else [""]
    out.write_text("\n".join(lines + notes).rstrip("\n") + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
