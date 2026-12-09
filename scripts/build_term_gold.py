"""Derive the term gold for every clip from the person-verified verbatim transcripts, by one rule.

A word in the verified transcript is a technical term when it is
  - an acronym (all capitals, 2+ letters: KL, PCA, GAN, VGG), or
  - code-like (camelCase, snake_case, digits inside: pix2pix), or
  - uncommon in everyday English (word frequency zipf < 4.0, 4+ letters), excluding -ly adverbs.

The rule does not look at the slides, so the gold does not lean towards the slide-based
conditions. Words the annotator marked unclear ([?]) and spellings listed in --exclude
(the annotator's spelling of a word that could not be pinned down) are left out.

  python scripts/build_term_gold.py --dir data/private/<lecture> --exclude factoable nonlineary
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from lsa.slides import _zipf
from lsa.terms import is_code_like


def is_term(w: str) -> bool:
    if len(w) >= 2 and w.isupper() and w.isalpha():
        return True
    if is_code_like(w) or re.search(r"[A-Za-z]\d|\d[A-Za-z]", w):
        return True
    low = w.lower()
    return len(low) >= 4 and not low.endswith("ly") and _zipf(low) < 4.0


def main() -> None:
    from lsa.goldtext import read_verbatim

    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--exclude", nargs="*", default=[])
    args = ap.parse_args()
    d = Path(args.dir)
    excl = {w.lower() for w in args.exclude}
    clips = [c["id"] for c in json.loads((d / "clips.json").read_text(encoding="utf-8"))["clips"]]
    # two versions: context-decided spans {..} left out (primary) / included (sensitivity)
    for context, suffix in ((False, ""), (True, ".context")):
        summary = {}
        for cid in clips:
            text = read_verbatim(d / "gold" / f"{cid}_verbatim.txt", context=context)
            terms = [w for w in re.findall(r"[A-Za-z][A-Za-z0-9_]*", text) if is_term(w) and w.lower() not in excl]
            out = d / "gold" / f"{cid}{suffix}.txt"
            if not suffix and out.exists() and not (d / "gold" / f"{cid}_manual.txt").exists():
                out.replace(d / "gold" / f"{cid}_manual.txt")  # keep any hand-made list for reference
            out.write_text(f"# {cid}: term gold derived by rule from {cid}_verbatim.txt "
                           f"({'context spans included' if context else 'context spans left out'})\n"
                           + "\n".join(terms) + "\n", encoding="utf-8")
            summary[cid] = terms
            print(f"{cid}{suffix}: {len(terms)} term occurrences, {len(set(t.lower() for t in terms))} distinct")
        (d / "gold" / f"terms_by_rule{suffix}.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1),
                                                                encoding="utf-8")


if __name__ == "__main__":
    main()
