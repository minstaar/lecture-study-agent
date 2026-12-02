"""Draft the verbatim gold for the remaining clips, with technical-term slots left blank.

A person correcting a draft drifts towards it (anchoring). To keep the primary metric
(term recall) independent of any system, the draft comes from Whisper large-v3 (no hints)
and every word that could be a technical term is replaced by "____", so the person has
to listen and write each term themself. Non-term words stay as scaffolding; the secondary
whole-text WER may therefore lean towards Whisper, and that is reported with the result.

A word is blanked when it appears in the slide vocabulary, looks like code or an acronym,
or is uncommon in everyday English (word frequency below 3.5).

  python scripts/make_draft_transcripts.py --dir data/private/cv/1119 --clips clip2 clip3 ... \
      --slides data/private/cv/1119/slides_14.pdf data/private/cv/1119/slides_15.pdf
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from lsa.slides import _zipf, load_slides
from lsa.terms import hotword_list, is_code_like

BLANK = "____"


def blank_terms(text: str, vocab: set[str], fill: bool = False) -> tuple[str, int]:
    """Blank (or, with fill=True, mark as ⟦word⟧) every word that could be a technical term."""
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        w = m.group(0)
        low = w.lower()
        if (low in vocab or is_code_like(w) or (w.isupper() and len(w) >= 2)
                or (len(low) >= 4 and _zipf(low) < 3.5)):
            n += 1
            return f"⟦{w}⟧" if fill else BLANK
        return w

    return re.sub(r"[A-Za-z][A-Za-z0-9_\-]*", repl, text), n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--clips", nargs="+", required=True)
    ap.add_argument("--slides", nargs="+", required=True)
    ap.add_argument("--fill", action="store_true",
                    help="keep Whisper's words in the term slots, marked ⟦like this⟧ (faster to check, but anchors the term gold)")
    ap.add_argument("--force", action="store_true", help="overwrite existing drafts")
    args = ap.parse_args()
    d = Path(args.dir)
    meta = {c["id"]: c for c in json.loads((d / "clips.json").read_text(encoding="utf-8"))["clips"]}
    segs = json.loads((d / "whisper_large-v3.json").read_text(encoding="utf-8"))["segments"]
    slides = [s for pdf in args.slides for s in load_slides(pdf)]
    vocab = {w.lower() for t in hotword_list(slides, 400) for w in re.split(r"[\s_\-]+", t) if len(w) >= 3}

    for cid in args.clips:
        out = d / "gold" / f"{cid}_verbatim.txt"
        if out.exists() and not args.force:
            print(f"{cid}: {out.name} exists, not overwritten")
            continue
        c = meta[cid]
        text = " ".join(s["text"] for s in segs if s["end"] > c["start"] and s["start"] < c["end"])
        drafted, n = blank_terms(text, vocab, fill=args.fill)
        how = ("# 초안: Whisper 전사 그대로입니다. 전문용어로 보이는 단어는 ⟦이렇게⟧ 표시했습니다. 들으면서 고쳐 주세요.\n"
               "# - ⟦ ⟧ 안의 단어는 특히 주의해서 들어 주세요. 다르게 들리면 고치고, 안 들리면 [?] 로 바꿉니다. 표시는 지우지 않아도 됩니다.\n"
               if args.fill else
               "# 초안: Whisper 전사에서 전문용어로 보이는 자리를 ____ 로 비웠습니다. 들으면서 고쳐 주세요.\n"
               "# - ____ 는 들린 단어로 채웁니다. 안 들리면 [?] 로 바꿉니다. (____ 가 남아 있으면 채점에서 빠집니다)\n")
        out.write_text(
            f"# {cid}  원본 {int(c['start'] // 60):02d}:{int(c['start'] % 60):02d}–{int(c['end'] // 60):02d}:{int(c['end'] % 60):02d}\n"
            + how +
            "# - 남아 있는 단어도 틀릴 수 있습니다. 다르게 들리면 고치고, 빠진 말은 넣고, 없던 말은 지웁니다.\n"
            "# - 한국어로 말한 부분은 Whisper가 영어로 옮기거나 빠뜨렸을 수 있습니다. 들린 대로 한글로 적어 주세요.\n"
            "# - 슬라이드를 보고 들리지 않은 말을 채우지 마세요. '#' 로 시작하는 줄은 채점에서 무시됩니다.\n"
            f"{drafted}\n",
            encoding="utf-8")
        print(f"{cid}: {len(text.split())} words, {n} blanks -> {out.name}")


if __name__ == "__main__":
    main()
