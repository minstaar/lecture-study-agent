"""Judge every correction edit against the human-listened verbatim gold.

The verbatim gold is what the annotator heard, so instead of listening again, each edit is
judged by whether it brings its utterance closer to the gold:

  1. Align the clip's Clova text to the gold (word alignment) to find the gold words that
     belong to each Clova utterance.
  2. For one edit at a time, compare the utterance's word error against that gold window
     before and after applying it: lower = 맞게 고침 (O), higher = 잘못 바꿈 (X), same = ?.

Math is compared in spoken form, because the annotator wrote what was said:
p(x|z) -> "p of x given z", θ -> "theta", φ -> "phi".

Writes docs/results/edit_judgment.md (aggregates only) and <dir>/review/judged.json (private).
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import jiwer

from lsa.clova import parse_clova
from lsa.metrics import normalize

ROOT = Path(__file__).resolve().parents[1]
SKIP = ("no change", "original not found", "only fillers", "only deletes")


def spoken(text: str) -> str:
    t = text
    for a, b in [("𝜃", " theta "), ("θ", " theta "), ("𝜙", " phi "), ("φ", " phi "), ("ϕ", " phi "),
                 ("|", " given "), ("(", " of "), (")", " "), ("_", " ")]:
        t = t.replace(a, b)
    t = re.sub(r"\b([pq])([xz])\b", r"\1 \2", t, flags=re.I)  # "pz" -> "p z"
    return normalize(t.replace("⟦", " ").replace("⟧", " ").replace("[?]", " "))


def gold_text(path: Path) -> str:
    return "\n".join(ln for ln in path.read_text(encoding="utf-8").splitlines() if not ln.lstrip().startswith("#"))


def local_errors(gold_words: list[str], text: str) -> int:
    hyp = spoken(text)
    ref = " ".join(gold_words)
    if not ref:
        return len(hyp.split())
    o = jiwer.process_words(ref, hyp if hyp else "∅")
    return o.substitutions + o.deletions + o.insertions


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--clova", required=True)
    ap.add_argument("--context", action="store_true", help="include gold spans decided from context ({...})")
    args = ap.parse_args()
    from lsa.goldtext import read_verbatim

    suffix = ".context" if args.context else ""
    d = Path(args.dir)
    meta = json.loads((d / "clips.json").read_text(encoding="utf-8"))
    cues = parse_clova(args.clova, meta["total_seconds"])
    edits = json.loads((d / "runs" / "edits.json").read_text(encoding="utf-8"))

    # gold window (list of gold words) for every cue, via clip-level alignment
    window: dict[int, list[str]] = {}
    for clip in meta["clips"]:
        gold = spoken(read_verbatim(d / "gold" / f"{clip['id']}_verbatim.txt", context=args.context)).split()
        idx = list(range(clip["cue_first"], clip["cue_last"] + 1))
        toks, owner = [], []
        for i in idx:
            w = spoken(cues[i].text).split()
            toks += w
            owner += [i] * len(w)
        o = jiwer.process_words(" ".join(gold), " ".join(toks))
        span = defaultdict(list)  # cue -> gold indices
        for a in o.alignments[0]:
            hyp_range = range(a.hyp_start_idx, a.hyp_end_idx)
            cues_here = {owner[h] for h in hyp_range} or {owner[min(a.hyp_start_idx, len(owner) - 1)]}
            for c in cues_here:
                span[c] += list(range(a.ref_start_idx, a.ref_end_idx))
        for c in idx:
            g = span.get(c, [])
            window[c] = gold[max(min(g) - 3, 0):max(g) + 4] if g else []

    applied = defaultdict(Counter)
    refused = Counter()
    rows = []
    for where, conds in edits.items():
        ci = int(re.search(r"cue(\d+)", where).group(1))
        text = cues[ci].text
        for cond, lst in conds.items():
            for e in lst:
                if not e["applied"] and (not e.get("rejected") or e["rejected"].startswith(SKIP)):
                    continue
                if e["original"] not in text:
                    continue
                before = local_errors(window[ci], text)
                after = local_errors(window[ci], text.replace(e["original"], e["corrected"], 1))
                v = "O" if after < before else "X" if after > before else "?"
                rows.append({"where": where, "cond": cond, "original": e["original"], "corrected": e["corrected"],
                             "applied": e["applied"], "rejected": e.get("rejected", ""), "verdict": v,
                             "errors_before": before, "errors_after": after})
                if e["applied"]:
                    applied[cond][v] += 1
                else:
                    refused[v] += 1

    (d / "review").mkdir(exist_ok=True)
    (d / "review" / f"judged{suffix}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = ["# 용어 교정 결과 · 수정별 평가", "",
             "교정 제안을 하나씩 적용해, 녹음을 듣고 받아 적은 문장과의 단어 오류가 줄었는지 비교했습니다.",
             "수식은 읽는 형태로 비교했습니다. 슬라이드를 주지 않은 조건은 `noslide`, 정렬된 슬라이드를 준 조건은 `aligned`, 슬라이드 재검색을 허용한 조건은 `agent`입니다.", "",
             "| 교정 조건 | 적용된 수정 | 맞게 고침 | 잘못 바꿈 | 변화 없음 | 개선 비율 (변화 없음 제외) |", "|---|---|---|---|---|---|"]
    for cond in ("noslide", "aligned", "agent"):
        c = applied[cond]
        n = sum(c.values())
        prec = f"{c['O'] / (c['O'] + c['X']):.0%}" if c["O"] + c["X"] else "-"
        lines.append(f"| {cond} | {n} | {c['O']} | {c['X']} | {c['?']} | {prec} |")
    lines += ["", f"규칙 검사에서 거부된 수정 {sum(refused.values())}건: 적용하면 오류가 줄어드는 경우 {refused['O']}건, "
                  f"오류가 늘어나는 경우 {refused['X']}건, 변화 없음 {refused['?']}건."]
    if args.context:
        lines.insert(1, "\n강의 문맥으로 판단한 수식 기호(θ, φ)도 정답에 넣어 같은 방식으로 채점했습니다. "
                        "[주 결과](edit_judgment.md)에서 문맥으로 판단한 기호를 제외한 집계를 볼 수 있습니다.")
    (ROOT / "docs" / "results" / f"edit_judgment{suffix}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
