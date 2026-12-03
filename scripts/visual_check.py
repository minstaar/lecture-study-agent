"""Check slide-alignment labels against the slides actually shown in the video.

For every sampled frame that clearly shows a slide (see lsa/visual.py) we ask
whether the gold label at that moment includes that slide. Because a camera cut
to the slide can lag or lead the speech a little, a frame within `--tolerance`
seconds of a label boundary also counts as agreeing with the neighbouring label.

Writes data/work/ocw-6.0001/lecNN/visual_obs.json and docs/review/visual_check.md
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from lsa.gold import load
from lsa.visual import observe
from lsa.vtt import parse_vtt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ocw-6.0001"
WORK = ROOT / "data" / "work" / "ocw-6.0001"
GOLD = ROOT / "data" / "gold" / "ocw-6.0001"


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def runs(obs):
    """Merge consecutive observations of the same slide into (start, end, slide) runs."""
    out = []
    for o in obs:
        if out and out[-1][2] == o.slide and o.time - out[-1][1] <= 3:
            out[-1][1] = o.time
        else:
            out.append([o.time, o.time, o.slide])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lectures", type=int, nargs="+", default=[1, 6, 10])
    ap.add_argument("--tolerance", type=float, default=5.0)
    args = ap.parse_args()

    report = ["# 영상으로 확인한 슬라이드 라벨", "",
              "영상에서 슬라이드가 보인 초마다, 화면 속 슬라이드와 기준 라벨이 가리키는 PDF 페이지를 대조했습니다.",
              "카메라만 비친 구간은 이 확인에 포함되지 않습니다. [라벨 작성 방법](../data.md#슬라이드-정렬에-쓴-정답)", ""]
    for lec in args.lectures:
        name = f"lec{lec:02d}"
        cache = WORK / name / "visual_obs.json"
        if cache.exists():
            from lsa.visual import Observation
            obs = [Observation(**o) for o in json.loads(cache.read_text(encoding="utf-8"))]
        else:
            obs = observe(RAW / name / "video.mp4", RAW / name / "slides.pdf")
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps([asdict(o) for o in obs]), encoding="utf-8")
        segs = load(GOLD / name / "alignment.json", parse_vtt(RAW / name / "captions.vtt"))

        agree, disagree = 0, []
        for o in obs:
            ok = any(s.start - args.tolerance <= o.time < s.end + args.tolerance and o.slide in s.slides for s in segs)
            if ok:
                agree += 1
            else:
                label = next((s.slides for s in segs if s.start <= o.time < s.end), None)
                disagree.append((o.time, o.slide, label))
        total = agree + len(disagree)
        seen = sorted({o.slide for o in obs})
        report += [f"## {name}", "",
                   f"- 슬라이드가 보인 프레임: {total}개 (1초 간격), 확인된 슬라이드 {len(seen)}종",
                   f"- 라벨과 일치: **{agree}/{total}** ({agree / total:.1%})" if total else "- 슬라이드 화면이 나온 프레임 없음 (카메라만 촬영)", ""]
        if disagree:
            report += ["| 시각 | 화면의 슬라이드 | 라벨 |", "|---|---|---|"]
            merged = runs([type("O", (), {"time": t, "slide": s})() for t, s, _ in disagree])
            for start, end, slide in merged:
                label = next((s.slides for s in segs if s.start <= start < s.end), None)
                report.append(f"| {mmss(start)}–{mmss(end)} | p{slide} | {label} |")
            report.append("")
        print(f"{name}: {len(obs)} slide frames, agree {agree}/{total}")
    out = ROOT / "docs" / "review" / "visual_check.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(report), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
