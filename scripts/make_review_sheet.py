"""Write a review sheet for the draft slide-alignment labels.

For every boundary it lists the slide, a YouTube link that jumps to the moment the
slide starts (OCW lectures are also on YouTube), and the words spoken there, so a
reviewer can check each boundary in a few seconds. Medium-confidence boundaries
come first.

  python scripts/make_review_sheet.py   ->  docs/review/alignment_review.md
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from lsa.gold import load
from lsa.slides import load_slides
from lsa.vtt import parse_vtt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ocw-6.0001"
GOLD = ROOT / "data" / "gold" / "ocw-6.0001"
OUT = ROOT / "docs" / "review" / "alignment_review.md"


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def main() -> None:
    lines = [
        "# 슬라이드 정렬 라벨 검수표",
        "",
        "Claude가 자막과 슬라이드 텍스트를 대조해 만든 라벨의 검수표입니다. 아래 시각 링크로 영상에서 슬라이드가 바뀌는 지점을 찾을 수 있습니다.",
        "",
        "영상 속 슬라이드를 PDF의 해당 페이지와 비교합니다.",
        "라벨과 다르면 `판정` 칸에 올바른 슬라이드나 시작 시각을 적습니다.",
        "`medium`은 초안에서 확신도가 낮았던 구간입니다.",
        "`영상 확인 ✓`는 영상에서 해당 슬라이드가 보인 구간입니다. [영상 검증 결과](visual_check.md)",
        "확인이 필요한 구간을 각 표 앞에 배치했습니다.",
        "",
    ]
    for lec_dir in sorted(GOLD.iterdir()):
        raw = RAW / lec_dir.name
        cues = parse_vtt(raw / "captions.vtt")
        slides = {s.number: s for s in load_slides(raw / "slides.pdf")}
        src = json.loads((raw / "source.json").read_text(encoding="utf-8"))
        yt = re.search(r"_([A-Za-z0-9_-]{11})\.vtt$", src["captions.vtt"]).group(1)
        labels = json.loads((lec_dir / "alignment.json").read_text(encoding="utf-8"))
        segs = load(lec_dir / "alignment.json", cues)
        obs_file = ROOT / "data" / "work" / "ocw-6.0001" / lec_dir.name / "visual_obs.json"
        obs = json.loads(obs_file.read_text(encoding="utf-8")) if obs_file.exists() else []

        def seen_on_video(s) -> bool:
            # at least 3 frames inside the segment show one of its slides
            return sum(1 for o in obs if s.start <= o["time"] < s.end and o["slide"] in s.slides) >= 3

        checked = sum(seen_on_video(s) for s in segs)
        lines += [f"## {labels['lecture']}", "",
                  f"- 슬라이드 PDF: `data/raw/ocw-6.0001/{lec_dir.name}/slides.pdf`",
                  f"- 강의에서 다루지 않은 슬라이드(초안): {labels['not_discussed']}",
                  f"- 구간 {len(segs)}개 중 영상 프레임으로 확인된 구간 {checked}개, 사람 확인이 필요한 구간 {len(segs) - checked}개", "",
                  "| 영상 확인 | 확신 | 슬라이드 | 시작 | 이 시점에 하는 말 | 판정 |", "|---|---|---|---|---|---|"]
        for s in sorted(segs, key=lambda s: (seen_on_video(s), s.confidence != "medium", s.start)):
            sl = s.slides[0] if len(s.slides) == 1 else f"{s.slides[0]}–{s.slides[-1]}"
            title = slides[s.slides[0]].title.replace("|", "/")[:40]
            link = f"[{mmss(s.start)}](https://www.youtube.com/watch?v={yt}&t={max(int(s.start) - 2, 0)}s)"
            said = s.starts_with.replace("|", "/")
            mark = "✓" if seen_on_video(s) else ""
            lines.append(f"| {mark} | {s.confidence} | p{sl} {title} | {link} | {said} | |")
        lines.append("")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
