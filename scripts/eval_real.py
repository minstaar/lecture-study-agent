"""Score the real-lecture clips against the human gold (docs/eval_protocol_real.md).

Reads   <dir>/gold/clipN.txt      one spoken term per line ('#' starts a note, a trailing '?' = unsure, skipped)
        <dir>/runs/<cond>.json    clip text per condition
Writes  docs/results/real_lecture.md  aggregate numbers only (the clips stay private)
        <dir>/review_blind.md      every applied edit, shuffled, without condition names, for a person to judge

Statistics
- McNemar exact test on paired term occurrences for the primary comparison
  (clova+noslide vs clova+aligned); other comparisons are exploratory.
- 95% bootstrap CI over clips (10,000 resamples) for recall and over-correction differences.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from lsa.metrics import normalize, score_terms
from lsa.slides import load_slides
from lsa.terms import hotword_list

ROOT = Path(__file__).resolve().parents[1]
COMPARISONS = [
    ("clova+noslide", "clova+aligned", "Q1 (주): 교정 시 슬라이드 유무"),
    ("clova+aligned", "clova+agent", "Q2: 1회 교정 vs 근거를 더 찾는 에이전트"),
    ("whisper", "whisper+hint", "Q3: Whisper 용어 힌트 유무"),
    ("clova", "clova+aligned", "참고: 기존 앱 전사 원본 vs 슬라이드 교정"),
]


def shown(cond: str) -> str:
    """Name a condition in the public docs. The baseline runs are stored as clova*.json (the voice-note app
    whose export lsa/clova.py reads); the docs call it the app, since a Korean-tuned service transcribing an
    English lecture is not a fair product comparison."""
    return cond.replace("clova", "app")


def read_gold(path: Path) -> list[str]:
    terms = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        t = ln.split("#", 1)[0].strip()
        if t and not t.endswith("?"):
            terms.append(t)
    return terms


def per_clip_counts(gold: list[str], text: str, candidates: set[str]):
    s = score_terms(gold, text, candidates)
    found_by_term = {}
    from collections import Counter

    g = Counter(normalize(t) for t in gold)
    for t, n in g.items():
        found_by_term[t] = n - s.missed.get(t, 0)
    return s, found_by_term


def mcnemar(found_a: list[dict], found_b: list[dict]) -> tuple[int, int, float]:
    """b = occurrences right only in A, c = right only in B (paired by term within each clip)."""
    b = c = 0
    for fa, fb in zip(found_a, found_b):
        for t in fa:
            b += max(0, fa[t] - fb[t])
            c += max(0, fb[t] - fa[t])
    p = binomtest(min(b, c), b + c, 0.5).pvalue if b + c else 1.0
    return b, c, p


def bootstrap(clip_rows_a, clip_rows_b, seed=0, n=10_000):
    rng = np.random.default_rng(seed)
    k = len(clip_rows_a)
    rec, over = [], []
    for _ in range(n):
        idx = rng.integers(0, k, k)
        sp = sum(clip_rows_a[i].spoken for i in idx)
        if sp == 0:
            continue
        rec.append((sum(clip_rows_b[i].found for i in idx) - sum(clip_rows_a[i].found for i in idx)) / sp)
        over.append(sum(clip_rows_b[i].extra for i in idx) - sum(clip_rows_a[i].extra for i in idx))
    return np.percentile(rec, [2.5, 97.5]), np.percentile(over, [2.5, 97.5])


def blind_review(d: Path, seed: int = 7) -> int:
    edits = json.loads((d / "runs" / "edits.json").read_text(encoding="utf-8"))
    items = {}
    for key, conds in edits.items():
        for cond, lst in conds.items():
            for e in lst:
                if e["applied"]:
                    items.setdefault((key, e["original"], e["corrected"]), set()).add(cond)
    rows = list(items.items())
    random.Random(seed).shuffle(rows)
    lines = ["# 변경 판정표 (조건 이름 없이 섞음, 비공개)", "",
             "녹음을 들으며 각 변경이 맞으면 `O`, 틀리면 `X`, 판단할 수 없으면 `?`를 `판정` 칸에 적어 주세요.", "",
             "| # | 위치 | 원래 | 바뀐 것 | 판정 | 메모 |", "|---|---|---|---|---|---|"]
    key_map = {}
    for i, ((key, o, c), conds) in enumerate(rows, 1):
        lines.append(f"| {i} | {key} | {o} | {c} |  |  |")
        key_map[i] = {"where": key, "original": o, "corrected": c, "conditions": sorted(conds)}
    (d / "review_blind.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "review_blind_key.json").write_text(json.dumps(key_map, ensure_ascii=False, indent=1), encoding="utf-8")
    return len(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--slides", nargs="+", required=True)
    ap.add_argument("--context", action="store_true",
                    help="sensitivity analysis: include gold spans decided from context ({...}) instead of leaving them out")
    args = ap.parse_args()
    suffix = ".context" if args.context else ""
    d = Path(args.dir)
    meta = json.loads((d / "clips.json").read_text(encoding="utf-8"))
    clip_ids = [c["id"] for c in meta["clips"]]
    golds = {cid: read_gold(d / "gold" / f"{cid}{suffix}.txt") for cid in clip_ids}
    if not any(golds.values()):
        raise SystemExit("gold files are empty: write the spoken terms first")
    slides = [s for pdf in args.slides for s in load_slides(pdf)]
    candidates = set(hotword_list(slides, 300)) | {t for g in golds.values() for t in g}
    conds = [p.stem for p in (d / "runs").glob("*.json") if p.stem not in ("agent_traces", "edits")]

    table, found = {}, {}
    for cond in conds:
        texts = json.loads((d / "runs" / f"{cond}.json").read_text(encoding="utf-8"))
        rows = [per_clip_counts(golds[cid], texts[cid], candidates) for cid in clip_ids]
        table[cond] = [r[0] for r in rows]
        found[cond] = [r[1] for r in rows]

    spoken = sum(len(g) for g in golds.values())
    lines = ["# 실제 수업 녹음 평가 결과" + (" — 민감도 분석 (문맥으로 정한 정답 포함)" if args.context else ""), "",
             f"사전 등록: [docs/eval_protocol_real.md](../eval_protocol_real.md). 클립 {len(clip_ids)}개 "
             f"(총 {sum(c['end'] - c['start'] for c in meta['clips']) / 60:.1f}분), 정답 용어 발화 {spoken}개(사람이 직접 듣고 작성).",
             ("정답 작성자가 소리만으로는 정할 수 없어 강의 문맥으로 정한 자리(수식 기호 θ, φ 9곳)를 **포함**한 결과다. "
              "주 결과는 [real_lecture.md](real_lecture.md)."
              if args.context else
              "정답 작성자가 소리만으로는 정할 수 없어 강의 문맥으로 정한 자리(수식 기호 θ, φ 9곳)는 **제외**했다. "
              "포함한 결과는 [real_lecture.context.md](real_lecture.context.md)."),
             "결과는 집계 수치만 공개합니다. 용어 재현율은 정답 용어 발화 중 맞게 받아 적은 비율입니다.", "",
             "`app`은 기존에 쓰던 한국어 음성 기록 앱의 전사본입니다. 한국어에 맞춰진 서비스로 영어 수업을 받아 적은 결과라, "
             "서비스의 일반적인 성능을 뜻하지 않습니다. `noslide`는 슬라이드 없이 교정, `aligned`는 정렬된 슬라이드를 주고 교정, "
             "`agent`는 재검색을 허용한 교정입니다. `whisper`는 힌트 없이 전사한 조건이고, `whisper+hint`는 슬라이드 용어를 전사 힌트로 준 조건입니다.", "",
             "| 조건 | 용어 재현율 | 실제 발화에 없는 용어 삽입 |", "|---|---|---|"]
    for cond in sorted(table):
        rows = table[cond]
        f, sp, ex = sum(r.found for r in rows), sum(r.spoken for r in rows), sum(r.extra for r in rows)
        lines.append(f"| {shown(cond)} | {f}/{sp} = {f / sp:.1%} | {ex} |")
    lines += ["", "| 비교 | A만 맞음 | B만 맞음 | McNemar p | 재현율 차이 95% CI (B−A) | 과잉 교정 차이 95% CI (B−A) |",
              "|---|---|---|---|---|---|"]
    for a, b, label in COMPARISONS:
        if a in table and b in table:
            bb, cc, p = mcnemar(found[a], found[b])
            ci_r, ci_o = bootstrap(table[a], table[b])
            lines.append(f"| {label}: {shown(a)} → {shown(b)} | {bb} | {cc} | {p:.3g} | [{ci_r[0]:+.1%}, {ci_r[1]:+.1%}] | [{ci_o[0]:+.0f}, {ci_o[1]:+.0f}] |")
    lines += ["", "사전에 정한 주 검정은 Q1입니다. 나머지 비교는 탐색적으로 진행했으며 다중 비교 보정을 적용하지 않았습니다. 강의 한 편과 강의자 한 명의 녹음을 대상으로 했습니다."]

    if "clova" in table:
        lines += ["", "## 교정 전후의 용어 오류", "",
                  "| 교정 조건 | 고친 용어 (원본 틀림 → 맞음) | 새로 생긴 오류 (원본 맞음 → 틀림) | 말하지 않은 용어 삽입 증가 |",
                  "|---|---|---|---|"]
        base_extra = sum(r.extra for r in table["clova"])
        for cond in ["clova+noslide", "clova+aligned", "clova+agent"]:
            if cond in table:
                broke, fixed, _ = mcnemar(found["clova"], found[cond])
                lines.append(f"| {shown(cond)} | {fixed} | {broke} | {sum(r.extra for r in table[cond]) - base_extra:+d} |")

    # Secondary: whole-text scoring against the verbatim gold (where it exists).
    verb = {cid: d / "gold" / f"{cid}_verbatim.txt" for cid in clip_ids}
    have = [cid for cid in clip_ids if verb[cid].exists()]
    if have:
        import re as _re

        from lsa.metrics import score as _score
        from lsa.terms import eval_vocabulary

        vocab = eval_vocabulary(slides) | {w for g in golds.values() for t in g for w in normalize(t).split()}
        from lsa.goldtext import read_verbatim

        refs = {cid: read_verbatim(verb[cid], context=args.context) for cid in have}
        lines += ["", f"## 문장 전체의 단어 오류율 (클립 {len(have)}개)", "",
                  "받아 적은 정답에서 들리지 않은 부분(`[?]`)은 채점에서 제외했습니다. WER는 전체 단어 오류율입니다.", "",
                  "| 조건 | WER | 용어 아닌 단어의 WER | 대체/삭제/삽입 |", "|---|---|---|---|"]
        for cond in sorted(table):
            texts = json.loads((d / "runs" / f"{cond}.json").read_text(encoding="utf-8"))
            ss = [_score(refs[cid], texts[cid], vocab) for cid in have]
            words = sum(s.words for s in ss)
            err = sum(s.substitutions + s.deletions + s.insertions for s in ss)
            nt_tot = sum(s.words - s.term_total for s in ss)
            nt_err = sum(round(s.nonterm_wer * (s.words - s.term_total)) for s in ss)
            lines.append(f"| {shown(cond)} | {err / words:.1%} | {nt_err / nt_tot:.1%} | "
                         f"{sum(s.substitutions for s in ss)}/{sum(s.deletions for s in ss)}/{sum(s.insertions for s in ss)} |")
    out = ROOT / "docs" / "results" / f"real_lecture{suffix}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
