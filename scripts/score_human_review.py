"""Score the filled blind review sheet (scripts/make_human_review.py) against its key.

Part A: the reviewer's slide for each chunk, compared with the gold (made by Claude), the agent-corrected alignment,
        and the automatic alignment before the agent's fixes. Answers: a candidate number, `x` (none of the
        candidates), a slide number written as `s<N>`, or `?`. Reported per stratum, since disagreements were
        sampled in full and agreements only in part.
Part B/C: O / X / ? per sentence.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from scipy.stats import binomtest


def slide_at(meta: dict, t: float) -> int:
    prev = [s for s in meta["sections"] if s["start"] <= t]
    return prev[-1]["slide"] if prev else meta["sections"][0]["slide"]


def answers(sheet: str) -> dict[str, str]:
    out, cur = {}, None
    for line in sheet.splitlines():
        m = re.match(r"\*\*\[([A-Z][\d.]+)\]\*\*", line)
        if m:
            cur = m.group(1)
        elif line.startswith("- 판정:") and cur:
            out[cur] = line[len("- 판정:"):].strip()
    return out


def reviewer_slide(ans: str, cands: list[int]) -> int | str:
    """A slide number, "none" (none of the candidates, slide not named) or "?"."""
    a = ans.strip().lower()
    if m := re.match(r"s(\d+)", a):
        return int(m.group(1))
    if a[:1].isdigit() and 1 <= int(re.match(r"\d+", a).group()) <= len(cands):
        return cands[int(re.match(r"\d+", a).group()) - 1]
    if a.startswith("x"):
        return "none"
    return "?"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--review", default="data/private/review")
    ap.add_argument("--ko", required=True, help="Korean lecture dir")
    args = ap.parse_args()
    rv, ko = Path(args.review), Path(args.ko)
    key = json.loads((rv / "key.json").read_text(encoding="utf-8"))
    ans = answers((rv / "review.md").read_text(encoding="utf-8"))
    before = json.loads((ko / "workspace" / "lecture.json").read_text(encoding="utf-8"))
    gold_all = json.loads((ko / "gold_alignment.json").read_text(encoding="utf-8"))["chunks"]
    after = json.loads((ko / "workspace_test" / "lecture.json").read_text(encoding="utf-8"))

    # stratum sizes over the whole lecture, for weighting the sample
    n_dis = n_agr = 0
    for g in gold_all:
        if g["slides"]:
            a = slide_at(after, (g["start"] + g["end"]) / 2)
            n_agr += a in g["slides"]
            n_dis += a not in g["slides"]

    rows = []
    for item, k in key.items():
        if not item.startswith("A"):
            continue
        h = reviewer_slide(ans.get(item, "?"), k["candidates"])
        mid = (k["start"] + k["end"]) / 2
        rows.append({"item": item, "stratum": "agree" if k["agent"] in k["gold"] else "disagree", "human": h,
                     "gold": k["gold"], "agent": k["agent"], "before": slide_at(before, mid)})

    print("Part A")
    for r in rows:
        print(f"  {r['item']:4} {r['stratum']:8} human={r['human']!s:5} gold={r['gold']} agent={r['agent']} "
              f"before={r['before']}")
    summary = {}
    for st in ("disagree", "agree"):
        dec = [r for r in rows if r["stratum"] == st and r["human"] != "?"]
        n = sum(1 for r in rows if r["stratum"] == st)
        s = {"items": n, "decided": len(dec),
             "gold_ok": sum(r["human"] in r["gold"] for r in dec),
             "agent_ok": sum(r["human"] == r["agent"] for r in dec),
             "before_ok": sum(r["human"] == r["before"] for r in dec)}
        summary[st] = s
        print(f"  {st}: {n} items, {len(dec)} decided; gold contains reviewer's slide {s['gold_ok']}, "
              f"agent = reviewer {s['agent_ok']}, before-fix = reviewer {s['before_ok']}")
    d = [r for r in rows if r["stratum"] == "disagree" and r["human"] != "?"]
    g_only = sum(r["human"] in r["gold"] and r["human"] != r["agent"] for r in d)
    a_only = sum(r["human"] == r["agent"] and r["human"] not in r["gold"] for r in d)
    if g_only + a_only:
        p = binomtest(g_only, g_only + a_only).pvalue
        print(f"  disagreements: reviewer sided with gold {g_only}, with agent {a_only} (sign test p = {p:.3f})")
    # Lecture-wide estimate, weighting each stratum by its size. The agreement stratum is 93% of the lecture, so the
    # estimate rests on it; its interval (Clopper-Pearson) is the honest measure of how little 8 answers say.
    for name, col in (("agent", "agent_ok"), ("before fixes", "before_ok"), ("gold", "gold_ok")):
        a, dd = summary["agree"], summary["disagree"]
        if not a["decided"]:
            continue
        ra = a[col] / a["decided"]
        rd = dd[col] / dd["decided"] if dd["decided"] else 0.0
        ci = binomtest(a[col], a["decided"]).proportion_ci()
        est = (n_agr * ra + n_dis * rd) / (n_agr + n_dis)
        print(f"  {name}: agreement stratum ({n_agr} chunks) {a[col]}/{a['decided']} = {ra:.0%} "
              f"[95% CI {ci.low:.0%}–{ci.high:.0%}], disagreement stratum ({n_dis}) {rd:.0%} -> lecture {est:.0%}")

    for part in ("B", "C"):
        items = [(k, ans.get(k, "")) for k in key if k.startswith(part)]
        if not items:
            continue
        o = sum(a[:1].upper() == "O" for _, a in items)
        x = [(k, a) for k, a in items if a[:1].upper() == "X"]
        q = len(items) - o - len(x)
        print(f"Part {part}: {len(items)} sentences: O {o}, X {len(x)}, ? {q}")
        for k, a in x:
            print(f"  {k}: {a}")


if __name__ == "__main__":
    main()
