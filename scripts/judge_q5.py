"""Q5 (revised): check the explanation layer against the raw layer with a local LLM judge,
and compare with a second judge's saved verdicts.

  python scripts/judge_q5.py --dir data/private/cv/1119 [--other q5/judge_claude.json]

Reads <dir>/q5/pieces.json (raw vs explanation per piece). Writes <dir>/q5/judge_qwen.json (private)
and docs/results/explanation_layer.md (aggregates only).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from lsa.correct import chat

ROOT = Path(__file__).resolve().parents[1]

SYSTEM = """You check a study text against the speech-recognition transcript it was written from (a lecture on computer vision).
Notation in the study text:
- ⟪ ... ⟫ marks words the writer added (not in the transcript). Ignore them: they are already marked.
- [보충: ...] is a marked addition for the student. Ignore it.
- {decision|원문: heard} is a term or symbol the writer decided from context where the transcript says "heard".

Answer two things:
1. unsupported: true if, outside the marked parts, the study text states something the transcript does not say or
   changes its meaning (a new fact, a different claim, a wrong relation). Rewording, fixing grammar, and dropping
   fillers are fine. Recognition errors fixed in an obvious way are fine.
2. wrong_decisions: how many {decision|원문: heard} are wrong given the context of the transcript.
Return JSON: {"unsupported": bool, "unsupported_claims": [str], "wrong_decisions": int, "reason": str}"""

SCHEMA = {"type": "object", "properties": {
    "unsupported": {"type": "boolean"}, "unsupported_claims": {"type": "array", "items": {"type": "string"}},
    "wrong_decisions": {"type": "integer"}, "reason": {"type": "string"}},
    "required": ["unsupported", "unsupported_claims", "wrong_decisions", "reason"]}


def kappa(a: list[bool], b: list[bool]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--other", default="q5/judge_claude.json")
    ap.add_argument("--pieces", default="q5/pieces.json")
    ap.add_argument("--qwen-out", default="q5/judge_qwen.json")
    ap.add_argument("--out", default="explanation_layer.md")
    ap.add_argument("--title", default="# Q5. 설명 층 점검 (원문 층 기준)")
    args = ap.parse_args()
    d = Path(args.dir)
    pieces = json.loads((d / args.pieces).read_text(encoding="utf-8"))
    qwen = {}
    for p in pieces:
        resp = chat([{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": f"Transcript:\n{p['raw']}\n\nStudy text:\n{p['explanation']}"}],
                    schema=SCHEMA, num_ctx=8192, think=True)
        try:
            v = json.loads(resp["message"]["content"])
        except json.JSONDecodeError:
            v = {"unsupported": None, "unsupported_claims": [], "wrong_decisions": None, "reason": "unreadable"}
        qwen[p["id"]] = v
        print(p["id"], v.get("unsupported"), v.get("wrong_decisions"), (v.get("reason") or "")[:90], flush=True)
    (d / args.qwen_out).write_text(json.dumps(qwen, ensure_ascii=False, indent=1), encoding="utf-8")

    other = json.loads((d / args.other).read_text(encoding="utf-8"))["pieces"]
    ids = [p["id"] for p in pieces]
    decisions = sum(p["explanation"].count("|원문:") for p in pieces)
    qa = [bool(qwen[i]["unsupported"]) for i in ids]
    ca = [bool(other[i]["unsupported"]) for i in ids]
    qw = sum(int(qwen[i]["wrong_decisions"] or 0) for i in ids)
    cw = sum(int(other[i]["wrong_decisions"]) for i in ids)
    both = sum(x and y for x, y in zip(qa, ca))
    lines = [args.title, "",
             "사전 등록: [eval_protocol_real.md](../eval_protocol_real.md)의 Q5와 그 판정 방식 변경. Q1~Q4에서 쓰지 않은 새 구간 3개(약 6분), "
             f"설명 층 조각 {len(ids)}개, 문맥 판단 표시 `{{결정|원문}}` {decisions}개.",
             "기준은 녹음이 아니라 원문 층(Whisper 전사)이다. 판정자는 AI 둘이며, Claude가 먼저 판정해 저장한 뒤 qwen을 돌렸다. 사람 판정이 아니다.", "",
             "| 판정자 | 근거 없는 주장이 있는 조각 | 문맥 판단 정확도 |", "|---|---|---|",
             f"| Claude (개발 세션) | {sum(ca)}/{len(ids)} ({sum(ca) / len(ids):.0%}) | {decisions - cw}/{decisions} ({(decisions - cw) / decisions:.0%}) |",
             f"| qwen3:8b (로컬, 자동) | {sum(qa)}/{len(ids)} ({sum(qa) / len(ids):.0%}) | {decisions - qw}/{decisions} ({(decisions - qw) / decisions:.0%}) |",
             "", f"두 판정자의 \"근거 없는 주장\" 일치: {sum(x == y for x, y in zip(qa, ca))}/{len(ids)}, "
                 f"둘 다 문제로 본 조각 {both}개, Cohen's κ = {kappa(qa, ca):.2f}.", "",
             "**사전 기준** (근거 없는 주장 조각 5% 이하, 문맥 판단 정확도 70% 이상): "
             + ("Claude 기준 " + ("충족" if sum(ca) / len(ids) <= 0.05 and (decisions - cw) / decisions >= 0.7 else "미충족"))
             + ", " + ("qwen 기준 " + ("충족" if sum(qa) / len(ids) <= 0.05 and (decisions - qw) / decisions >= 0.7 else "미충족")) + "."]
    (ROOT / "docs" / "results" / args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nper piece (qwen / claude):")
    for i in ids:
        print(f"  {i}: unsupported {qwen[i]['unsupported']!s:5} / {other[i]['unsupported']!s:5}  wrong {qwen[i]['wrong_decisions']} / {other[i]['wrong_decisions']}")


if __name__ == "__main__":
    main()
