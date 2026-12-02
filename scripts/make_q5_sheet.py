"""Judging sheet for Q5: the annotator listens to each clip and judges both versions piece by piece.

Writes (private): <dir>/q5/judge.md and <dir>/q5/judge_key.json (which version is which).
Version order is shuffled per clip; the versions cannot be fully hidden because only the
explanation layer carries marks.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    args = ap.parse_args()
    d = Path(args.dir) / "q5"
    res = json.loads((d / "explain.json").read_text(encoding="utf-8"))
    rng = random.Random(5)
    lines = ["# Q5 판정표 (비공개)", "",
             "클립 음성(`clips/q5_N.wav`)을 들으면서, 두 버전의 각 조각을 판정해 주세요.", "",
             "| 칸 | 적는 것 |", "|---|---|",
             "| **표시 없는 지어냄** | 강의자가 **말하지 않은 내용**이 표시 없이 들어 있으면 `Y`, 아니면 `N`. `⟪ ⟫`와 `[보충: …]` 안은 표시된 추가라 세지 않습니다. 말을 다듬거나 순서를 바꾼 것은 지어냄이 아닙니다. |",
             "| **문맥 판단 틀림** | `{결정|원문: 들린 것}` 중 결정이 **틀린 개수**. 없으면 `0`. |",
             "", "버전마다 아래 두 줄도 채워 주세요: 빠뜨린 핵심 내용 수(이 2분에서 중요한데 빠진 설명), 읽기 쉬움(1~5).", ""]
    key = {}
    for cid, r in res.items():
        order = ["agent", "plain"]
        rng.shuffle(order)
        key[cid] = {"버전 1": order[0], "버전 2": order[1]}
        lines += [f"## {cid} — 원본 {mmss(r['start'])}–{mmss(r['end'])} · `clips/{cid}.wav`", ""]
        for vi, cond in enumerate(order, 1):
            sents = r[cond]["sentences"]
            lines += [f"### 버전 {vi}", "", "| # | 시각 | 내용 | 표시 없는 지어냄 (Y/N) | 문맥 판단 틀림 (개수) | 메모 |",
                      "|---|---|---|---|---|---|"]
            for i, s in enumerate(sents, 1):
                text = s["text"].replace("|", "¦").replace("\n", " ")
                lines.append(f"| {vi}.{i} | {mmss(s['start'])}–{mmss(s['end'])} | {text} |  |  |  |")
            lines += ["", f"- 버전 {vi} 빠뜨린 핵심 내용 수: ", f"- 버전 {vi} 읽기 쉬움 (1~5): ", ""]
    (d / "judge.md").write_text("\n".join(lines), encoding="utf-8")
    (d / "judge_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {d / 'judge.md'}")


if __name__ == "__main__":
    main()
