"""Evaluate the review agent against the pre-registered Q4 criteria (docs/eval_protocol_real.md).

Problem spans (gold, independent of any system): in each clip, align the human gold to the
Whisper transcript word by word; a problem is a gold technical term that Whisper got wrong or
missed, or a span the annotator could only decide from context ({...} in the gold).

Systems
  B0  nothing (Whisper as is)
  B1  rule: hand every word with confidence < 0.5 to a person
  A   review agent: keep / fix / ask_human per candidate span

Writes docs/results/review_agent.md (aggregates only).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import jiwer

from lsa.metrics import normalize, score_terms
from lsa.review_agent import words_from_segments

ROOT = Path(__file__).resolve().parents[1]


def gold_tokens(path: Path) -> list[tuple[str, bool, str]]:
    """(normalized token, decided-from-context?, raw word) for the gold, '?' parts dropped."""
    body = "\n".join(ln for ln in path.read_text(encoding="utf-8").splitlines() if not ln.lstrip().startswith("#"))
    body = body.replace("⟦", " ").replace("⟧", " ")
    body = re.sub(r"\S*\[\?\]\S*|(?<!\S)\?(?!\S)", " ", body)
    out = []
    for m in re.finditer(r"\{([^{}]*)\}|(\S+)", body):
        ctx = m.group(1) is not None
        raw = m.group(1) if ctx else m.group(2)
        for tok in normalize(raw).split():
            out.append((tok, ctx, raw))
    return out


def main() -> None:
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from build_term_gold import is_term

    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    args = ap.parse_args()
    d = Path(args.dir)
    meta = json.loads((d / "clips.json").read_text(encoding="utf-8"))
    words = words_from_segments(json.loads((d / "whisper_large-v3.json").read_text(encoding="utf-8"))["segments"])
    decisions = json.loads((d / "review_agent" / "decisions.json").read_text(encoding="utf-8"))
    minutes = sum(c["end"] - c["start"] for c in meta["clips"]) / 60

    tot = {"problems": 0, "A_cov": 0, "B1_cov": 0, "A_asks": 0, "B1_asks": 0, "A_asks_hit": 0, "B1_asks_hit": 0,
           "A_fixed_right": 0, "spans": 0, "keep": 0, "fix": 0, "ask": 0, "ctx": 0, "ctx_A": 0, "ctx_B1": 0}
    term_before = term_after = term_spoken = 0
    fixed_terms = broken_terms = 0
    for clip in meta["clips"]:
        cw = [w for w in words if clip["start"] <= w.start < clip["end"]]
        if not cw:
            continue
        first = cw[0].i
        # whisper tokens -> word index
        htoks, owner = [], []
        for w in cw:
            for t in normalize(w.text).split():
                htoks.append(t)
                owner.append(w.i)
        g = gold_tokens(d / "gold" / f"{clip['id']}_verbatim.txt")
        o = jiwer.process_words(" ".join(t for t, _, _ in g), " ".join(htoks))
        problems = []  # (word index lo, hi, is_context, gold token)
        for a in o.alignments[0]:
            for gi in range(a.ref_start_idx, a.ref_end_idx):
                tok, ctx, raw = g[gi]
                wrong = a.type != "equal"
                if ctx or (wrong and is_term(raw)):
                    if a.hyp_end_idx > a.hyp_start_idx:
                        lo, hi = owner[a.hyp_start_idx], owner[a.hyp_end_idx - 1]
                    else:  # deletion: the neighbouring Whisper word
                        k = min(a.hyp_start_idx, len(owner) - 1)
                        lo = hi = owner[k]
                    problems.append((lo, hi, ctx, tok))
        # dedupe problems on the same word range
        problems = sorted(set(problems))

        def hit(lo, hi):
            return any(plo - 1 <= hi and lo <= phi + 1 for plo, phi, _, _ in problems)

        # B1
        b1 = []
        for w in cw:
            if w.prob < 0.5:
                if b1 and w.i - b1[-1][1] <= 1:
                    b1[-1][1] = w.i
                else:
                    b1.append([w.i, w.i])
        # A
        da = [x for x in decisions if x["clip"] == clip["id"]]
        asks = [(x["span"]["first"], x["span"]["last"]) for x in da if x["action"] == "ask_human"]
        fixes = [x for x in da if x["applied"]]
        for plo, phi, ctx, tok in problems:
            tot["problems"] += 1
            tot["ctx"] += ctx
            # covered = handed to a person, or fixed CORRECTLY (the fix now contains the gold word),
            # as the protocol says; a wrong fix that touches the problem does not count
            a_cov = any(lo - 1 <= phi and plo <= hi + 1 for lo, hi in asks) or any(
                x["span"]["first"] - 1 <= phi and plo <= x["span"]["last"] + 1
                and tok in normalize(x["replacement"]).split() for x in fixes)
            b_cov = any(lo - 1 <= phi and plo <= hi + 1 for lo, hi in b1)
            tot["A_cov"] += a_cov
            tot["B1_cov"] += b_cov
            tot["ctx_A"] += a_cov and ctx
            tot["ctx_B1"] += b_cov and ctx
        tot["A_asks"] += len(asks)
        tot["B1_asks"] += len(b1)
        tot["A_asks_hit"] += sum(hit(lo, hi) for lo, hi in asks)
        tot["B1_asks_hit"] += sum(hit(lo, hi) for lo, hi in b1)
        tot["spans"] += len(da)
        tot["keep"] += sum(x["action"] == "keep" for x in da)
        tot["fix"] += len(fixes)
        tot["ask"] += len(asks)

        # term recall before / after the agent's fixes
        gold_terms = [ln.strip() for ln in (d / "gold" / f"{clip['id']}.txt").read_text(encoding="utf-8").splitlines()
                      if ln.strip() and not ln.startswith("#")]
        before_text = " ".join(w.text for w in cw)
        out = [w.text for w in cw]
        for x in fixes:
            i0 = x["span"]["first"] - first
            out[i0] = x["replacement"]
            for k in range(i0 + 1, x["span"]["last"] - first + 1):
                out[k] = ""
        after_text = " ".join(t for t in out if t)
        sb, sa = score_terms(gold_terms, before_text, set()), score_terms(gold_terms, after_text, set())
        term_spoken += sb.spoken
        term_before += sb.found
        term_after += sa.found
        for t in set(sb.missed) | set(sa.missed):
            diff = sb.missed.get(t, 0) - sa.missed.get(t, 0)
            fixed_terms += max(diff, 0)
            broken_terms += max(-diff, 0)

    P = tot["problems"]
    lines = ["# 다시 들어야 할 구간 찾기 (Q4)", "",
             "사전 등록: [eval_protocol_real.md](../eval_protocol_real.md)의 Q4. 입력은 Whisper large-v3 전사, 6개 클립 "
             f"{minutes:.1f}분. 문제 구간 {P}개(Whisper가 틀리거나 빠뜨린 용어 {P - tot['ctx']}개 + 정답 작성자가 문맥으로만 정한 곳 {tot['ctx']}개).",
             "", "| | 수정·검수 없음 | 확신도 0.5 미만 전부 전달 | **검수 에이전트** |", "|---|---|---|---|",
             f"| 문제 구간 재현율 (고쳤거나 사람에게 넘김) | 0/{P} | {tot['B1_cov']}/{P} = {tot['B1_cov'] / P:.0%} | {tot['A_cov']}/{P} = {tot['A_cov'] / P:.0%} |",
             f"| └ 문맥으로만 정할 수 있던 곳 | 0/{tot['ctx']} | {tot['ctx_B1']}/{tot['ctx']} | {tot['ctx_A']}/{tot['ctx']} |",
             f"| 사람에게 넘긴 구간 수 (괄호는 분당) | 0 | {tot['B1_asks']} ({tot['B1_asks'] / minutes:.1f}) | {tot['A_asks']} ({tot['A_asks'] / minutes:.1f}) |",
             f"| 넘긴 구간 중 실제 문제와 겹친 비율 | - | {tot['B1_asks_hit'] / max(tot['B1_asks'], 1):.0%} | {tot['A_asks_hit'] / max(tot['A_asks'], 1):.0%} |",
             f"| 용어 재현율 (자동 수정 후) | {term_before}/{term_spoken} = {term_before / term_spoken:.1%} | (수정 안 함) | {term_after}/{term_spoken} = {term_after / term_spoken:.1%} |",
             "", f"에이전트가 검토한 후보 {tot['spans']}개: 그대로 둠 {tot['keep']}, 자동 수정 {tot['fix']}, 사람에게 넘김 {tot['ask']}.",
             f"자동 수정이 고친 용어 {fixed_terms}개, 새 오류가 생긴 용어 {broken_terms}개.", ""]
    ok = (tot["A_cov"] >= tot["B1_cov"] and tot["A_asks"] <= tot["B1_asks"] / 2 and broken_terms <= fixed_terms)
    lines.append("사전 기준은 문제 구간 재현율을 유지하면서 사람이 확인할 양을 기존 규칙의 절반 이하로 줄이고, 새 용어 오류를 개선한 수 이하로 유지하는 것입니다. 평가 결과는 "
                 + ("**충족**" if ok else "**미충족**") + "입니다.")
    (ROOT / "docs" / "results" / "review_agent.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
