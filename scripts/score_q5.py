"""Score the annotator's Q5 judgments and check the pre-registered success criteria.

Reads <dir>/q5/judge.md (filled in), judge_key.json, explain.json.
Writes docs/results/explanation_layer.md (aggregates only).
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    args = ap.parse_args()
    d = Path(args.dir) / "q5"
    key = json.loads((d / "judge_key.json").read_text(encoding="utf-8"))
    res = json.loads((d / "explain.json").read_text(encoding="utf-8"))
    st = defaultdict(lambda: defaultdict(float))
    clip = None
    for ln in (d / "judge.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"## (q5_\d+)", ln)
        if m:
            clip = m.group(1)
            continue
        m = re.match(r"\|\s*(\d)\.(\d+)\s*\|", ln)
        if m and clip:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            cond = key[clip][f"버전 {m.group(1)}"]
            fab, wrong = cells[3].upper(), cells[4]
            if fab in ("Y", "N"):
                st[cond]["pieces"] += 1
                st[cond]["fab"] += fab == "Y"
            if wrong.isdigit():
                st[cond]["ctx_wrong"] += int(wrong)
            continue
        m = re.match(r"- 버전 (\d) 빠뜨린 핵심 내용 수:\s*(\d+)", ln)
        if m and clip:
            st[key[clip][f"버전 {m.group(1)}"]]["omit"] += int(m.group(2))
        m = re.match(r"- 버전 (\d) 읽기 쉬움 \(1~5\):\s*(\d)", ln)
        if m and clip:
            c = key[clip][f"버전 {m.group(1)}"]
            st[c]["read"] += int(m.group(2))
            st[c]["read_n"] += 1
    for cid, r in res.items():
        for cond in ("agent", "plain"):
            st[cond]["ctx"] += sum(s["text"].count("|원문:") for s in r[cond]["sentences"])
            st[cond]["marked"] += sum(s["text"].count("⟪") + s["text"].count("[보충") for s in r[cond]["sentences"])
    rows = []
    for cond, name in (("agent", "A 설명 층 (코드가 표시)"), ("plain", "B 단순 다시 쓰기")):
        s = st[cond]
        fab = s["fab"] / s["pieces"] if s["pieces"] else float("nan")
        acc = (1 - s["ctx_wrong"] / s["ctx"]) if s["ctx"] else float("nan")
        read = s["read"] / s["read_n"] if s["read_n"] else float("nan")
        rows.append((cond, name, s, fab, acc, read))
    a, b = rows[0], rows[1]
    ok = a[3] < b[3] and a[3] <= 0.05 and (a[4] >= 0.70 if a[2]["ctx"] else True)
    lines = ["# Q5. 설명 층 평가", "",
             "사전 등록: [eval_protocol_real.md](../eval_protocol_real.md)의 Q5. Q1~Q4에서 쓰지 않은 새 구간 3개(약 6분), "
             "정답 작성자가 녹음을 들으며 조각(약 20초)마다 판정했다. 모델은 두 쪽 모두 로컬 qwen3:8b.", "",
             "| | 판정한 조각 | 표시 없는 지어냄 | 문맥 판단 (틀림 / 전체) | 표시된 추가 (⟪⟫, [보충]) | 빠뜨린 핵심 내용 | 읽기 쉬움 (1~5) |",
             "|---|---|---|---|---|---|---|"]
    for cond, name, s, fab, acc, read in rows:
        ctx = f"{int(s['ctx_wrong'])} / {int(s['ctx'])}" if s["ctx"] else "-"
        lines.append(f"| {name} | {int(s['pieces'])} | {int(s['fab'])} ({fab:.0%}) | {ctx} | {int(s['marked'])} | {int(s['omit'])} | {read:.1f} |")
    lines += ["", "**사전 등록한 성공 기준** (A의 표시 없는 지어냄이 B보다 낮고 5% 이하, 문맥 판단 정확도 70% 이상): "
              + ("**충족**" if ok else "**미충족**")]
    (ROOT / "docs" / "results" / "explanation_layer.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
