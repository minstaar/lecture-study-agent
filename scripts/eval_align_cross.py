"""Cross-language slide alignment: word TF-IDF vs multilingual embeddings.

Development set: the three OCW lectures (English speech, English slides), with their gold labels.
The similarity variant is chosen there. Test set: a Korean lecture on English slides (private recording,
gold labelled from the transcript before any embedding run); the chosen variant is applied to it once.

Variants
  tfidf      the current word TF-IDF (Korean: kiwipiepy nouns, Latin words, numbers)
  embed      cosine similarity of multilingual sentence embeddings (lsa.embed)
  embed_s    embed, standardised per chunk and scaled to TF-IDF's typical spread (SPREAD): the path's
             skip/back costs were set on TF-IDF's scale, and embedding scores spread 2.7x wider (0.064 vs
             0.024 per chunk on OCW). Centring alone changes nothing (the path is invariant to a per-chunk
             shift). On OCW scales 0.005-0.024 gave 74.3-76.1% and 0.03-0.1 gave 69.6-72.7% (--scales);
             the rule (match TF-IDF's spread) was fixed before the test lecture was run
  hybrid     tfidf + embed_s. Added AFTER the first test run showed the two fail in different places
             (TF-IDF matches numbers and formulas, embeddings match meaning); its test result is post hoc

Usage:  python scripts/eval_align_cross.py [--test DIR]   (DIR holds gold_alignment.json, the slide PDFs
        listed in workspace/lecture.json, and workspace/transcript.json)
        python scripts/eval_align_cross.py --scales        (OCW only: embed_s accuracy for several SPREAD
        values, to show how much the choice of 0.024 matters; also prints the measured spreads)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lsa.align import align, make_chunks, tfidf_similarity
from lsa.embed import encode
from lsa.gold import load, slide_at
from lsa.slides import load_slides
from lsa.vtt import parse_vtt

ROOT = Path(__file__).resolve().parents[1]
RAW, WORK, GOLD = (ROOT / "data" / d / "ocw-6.0001" for d in ("raw", "work", "gold"))
SPREAD = 0.024  # mean per-chunk std of TF-IDF similarities over slides, OCW


def sims(chunks, slides, language):
    # tfidf_similarity, not similarity(): that now switches to embeddings when the languages differ, which made
    # the "tfidf" row equal the embed_s row (found by the clean-install check)
    out = {"tfidf": tfidf_similarity(chunks, slides, language)}
    e = encode([c.text for c in chunks]) @ encode([f"{s.title}. {s.text}" for s in slides]).T
    out["embed"] = e
    out["embed_s"] = SPREAD * (e - e.mean(axis=1, keepdims=True)) / (e.std(axis=1, keepdims=True) + 1e-9)
    t = out["tfidf"]
    out["hybrid"] = t + out["embed_s"]  # lexical + semantic, the TF-IDF part on its own scale
    return out


def score(chunks, slides, gold_of, variants, language):
    res = {}
    for name, sim in sims(chunks, slides, language).items():
        if name not in variants:
            continue
        path = align(chunks, slides, sim=sim)
        n = ok = near = top = 0
        for i, c in enumerate(chunks):
            g = gold_of(c)
            if not g:
                continue
            n += 1
            ok += path[i].slide in g
            near += min(abs(path[i].slide - x) for x in g) <= 1
            top += slides[int(np.argmax(sim[i]))].number in g
        res[name] = (n, ok, near, top)
    return res


def show(title, res):
    print(title)
    for name, (n, ok, near, top) in res.items():
        print(f"  {name:8s} n={n:3d}  path {ok / n:6.1%}  ±1 {near / n:6.1%}  best-slide-only {top / n:6.1%}")


def ocw_lectures():
    for lec in sorted(GOLD.iterdir()):
        slides = load_slides(RAW / lec.name / "slides.pdf")
        segs = load(lec / "alignment.json", parse_vtt(RAW / lec.name / "captions.vtt"))
        stt = json.loads((WORK / lec.name / "stt" / "large-v3__none.json").read_text(encoding="utf-8"))["segments"]
        chunks = [c for c in make_chunks(stt) if segs[0].start <= (c.start + c.end) / 2 < segs[-1].end]
        yield lec, slides, segs, chunks


SCALES = (0.005, 0.01, 0.015, 0.02, 0.024, 0.03, 0.04, 0.064, 0.1)


def scale_sweep() -> None:
    """embed_s on OCW with SPREAD replaced by each value in SCALES (path accuracy against the gold)."""
    t_std, e_std, hits, n = [], [], {s: 0 for s in SCALES}, 0
    for lec, slides, segs, chunks in ocw_lectures():
        t = tfidf_similarity(chunks, slides, "en")
        e = encode([c.text for c in chunks]) @ encode([f"{s.title}. {s.text}" for s in slides]).T
        t_std += list(t.std(axis=1))
        e_std += list(e.std(axis=1))
        z = (e - e.mean(axis=1, keepdims=True)) / (e.std(axis=1, keepdims=True) + 1e-9)
        gold = [slide_at(segs, (c.start + c.end) / 2) for c in chunks]
        n += sum(1 for g in gold if g)
        for s in SCALES:
            path = align(chunks, slides, sim=s * z)
            hits[s] += sum(1 for i, g in enumerate(gold) if g and path[i].slide in g)
    print(f"mean per-chunk spread (std over slides) on OCW: TF-IDF {np.mean(t_std):.4f}, "
          f"embeddings {np.mean(e_std):.4f} ({np.mean(e_std) / np.mean(t_std):.1f}x)")
    print(f"embed_s path accuracy on OCW ({n} chunks) by scale:")
    for s in SCALES:
        print(f"  {s:<6} {hits[s] / n:6.1%}{'  <- SPREAD' if s == SPREAD else ''}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test")
    ap.add_argument("--variants", default="tfidf,embed,embed_s,hybrid")
    ap.add_argument("--scales", action="store_true")
    args = ap.parse_args()
    if args.scales:
        scale_sweep()
        return
    variants = args.variants.split(",")
    total: dict = {}
    for lec, slides, segs, chunks in ocw_lectures():
        r = score(chunks, slides, lambda c: slide_at(segs, (c.start + c.end) / 2), variants, "en")
        show(f"OCW {lec.name}", r)
        for k, v in r.items():
            total[k] = tuple(a + b for a, b in zip(total.get(k, (0, 0, 0, 0)), v))
    show("OCW total (development)", total)
    if args.test:
        from lsa.lecture import _deck

        d = Path(args.test)
        meta = json.loads((d / "workspace" / "lecture.json").read_text(encoding="utf-8"))
        info = json.loads((d / "workspace" / "transcript.json").read_text(encoding="utf-8"))
        gold = json.loads((d / "gold_alignment.json").read_text(encoding="utf-8"))["chunks"]
        slides = _deck(meta["slides"])
        chunks = make_chunks(info["segments"])

        def gold_of(c):
            mid = (c.start + c.end) / 2
            g = next((g for g in gold if g["start"] <= mid <= g["end"]), None)
            return g["slides"] if g else None

        show(f"TEST {d.name} ({info['language']} speech)", score(chunks, slides, gold_of, variants, info["language"]))


if __name__ == "__main__":
    main()
