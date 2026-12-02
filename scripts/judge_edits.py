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
    lines = ["# 교정 판정: 사람이 들은 정답 기준", "",
             "각 수정을 하나씩 적용해, 그 발화가 정답(정답 작성자가 녹음을 듣고 받아 적은 문장)에 가까워졌는지로 판정했다.",
             "수식은 읽은 형태로 비교했다(예: p(x|z) → p of x given z). 스크립트: `scripts/judge_edits.py`.", "",
             "| 교정 조건 | 적용된 수정 | 맞게 고침 | 잘못 바꿈 | 변화 없음 | 정밀도 O/(O+X) |", "|---|---|---|---|---|---|"]
    for cond in ("noslide", "aligned", "agent"):
        c = applied[cond]
        n = sum(c.values())
        prec = f"{c['O'] / (c['O'] + c['X']):.0%}" if c["O"] + c["X"] else "-"
        lines.append(f"| {cond} | {n} | {c['O']} | {c['X']} | {c['?']} | {prec} |")
    lines += ["", f"안전장치가 막은 수정 {sum(refused.values())}건: 적용했다면 맞게 고쳤을 것 {refused['O']}건, "
                  f"잘못 바꿨을 것 {refused['X']}건, 변화 없음 {refused['?']}건."]
    if args.context:
        lines.insert(1, "\n민감도 분석: 정답 작성자가 강의 문맥으로 정한 자리(수식 기호 θ, φ)를 포함한 판정. "
                        "주 결과는 [edit_judgment.md](edit_judgment.md).")
    (ROOT / "docs" / "results" / f"edit_judgment{suffix}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
