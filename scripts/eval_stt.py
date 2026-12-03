"""Score every STT run against the human captions.

Writes docs/results/stt.md with WER, slide-term error rate (TER) and the WER on
non-term words (to check that hinting terms does not hurt everything else).
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from lsa.metrics import score, term_mistakes
from lsa.slides import load_slides
from lsa.terms import eval_vocabulary
from lsa.vtt import cues_text, parse_vtt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ocw-6.0001"
WORK = ROOT / "data" / "work" / "ocw-6.0001"
OUT = ROOT / "docs" / "results" / "stt.md"


def pct(x: float) -> str:
    return f"{x * 100:.1f}%"


def main() -> None:
    rows = []
    totals = defaultdict(lambda: Counter())
    mistakes = defaultdict(Counter)
    for lec_dir in sorted(WORK.iterdir()):
        stt_dir = lec_dir / "stt"
        if not stt_dir.is_dir():
            continue
        raw = RAW / lec_dir.name
        cues = parse_vtt(raw / "captions.vtt")
        ref = cues_text(cues)
        # compare the same stretch of time: the reference drops OCW's recorded license notice
        t0, t1 = cues[0].start - 2.0, cues[-1].end + 2.0
        terms = eval_vocabulary(load_slides(raw / "slides.pdf"))
        for f in sorted(stt_dir.glob("*.json")):
            run = json.loads(f.read_text(encoding="utf-8"))
            hyp = " ".join(s["text"] for s in run["segments"] if s["end"] > t0 and s["start"] < t1)
            s = score(ref, hyp, terms)
            cond = (run["model"], run["hint"])
            rows.append((lec_dir.name, *cond, s, run["seconds"]))
            t = totals[cond]
            t["words"] += s.words
            t["word_err"] += round(s.wer * s.words)
            t["term_err"] += s.term_errors
            t["term_tot"] += s.term_total
            t["nonterm_err"] += round(s.nonterm_wer * (s.words - s.term_total))
            t["nonterm_tot"] += s.words - s.term_total
            t["seconds"] += run["seconds"]
            t["S"] += s.substitutions
            t["D"] += s.deletions
            t["I"] += s.insertions
            for ref_w, got in term_mistakes(ref, hyp, terms):
                mistakes[cond][(ref_w, got or "(빠짐)")] += 1

    lines = ["# 공개 강의 전사 · 슬라이드 용어 힌트 비교", "",
             "MIT OCW 강의 3편(142분)에서 Whisper에 슬라이드에 나온 용어를 힌트로 줄 때와 주지 않을 때를 비교했습니다. 사람이 작성한 자막으로 채점했습니다. [자료 설명](../data.md)", "",
             "- **WER**: 전체 단어 오류율",
             "- **TER (Term Error Rate)**: 슬라이드에 나오는 전문용어만 집계한 오류율",
             "- **나머지 단어 오류율**: 전문용어를 빼고 계산한 단어 오류율", "",
             "## 전체 결과", "",
             "| 모델 | 힌트 | WER | TER | 나머지 단어 오류율 | 대체/삭제/삽입 | 처리 시간 |", "|---|---|---|---|---|---|---|"]
    for cond, t in sorted(totals.items()):
        lines.append(f"| {cond[0]} | {cond[1]} | {pct(t['word_err'] / t['words'])} | {pct(t['term_err'] / t['term_tot'])} "
                     f"({t['term_err']}/{t['term_tot']}) | {pct(t['nonterm_err'] / t['nonterm_tot'])} | "
                     f"{t['S']}/{t['D']}/{t['I']} | {t['seconds']:.0f}s |")
    lines += ["", "## 강의별", "", "| 강의 | 모델 | 힌트 | WER | TER | 나머지 단어 오류율 |", "|---|---|---|---|---|---|"]
    for lec, model, hint, s, _ in rows:
        lines.append(f"| {lec} | {model} | {hint} | {pct(s.wer)} | {pct(s.ter)} ({s.term_errors}/{s.term_total}) | {pct(s.nonterm_wer)} |")
    for cond in sorted(mistakes):
        lines += ["", f"## 자주 틀린 용어: {cond[0]}, 힌트 {cond[1]}", "", "| 정답 | STT 결과 | 횟수 |", "|---|---|---|"]
        for (ref_w, got), n in mistakes[cond].most_common(15):
            lines.append(f"| {ref_w} | {got} | {n} |")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:16]))


if __name__ == "__main__":
    main()
