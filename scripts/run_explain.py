"""Run the explanation layer (agent, A) and the plain rewrite (B) on time windows of the lecture.

  python scripts/run_explain.py --dir data/private/<lecture> --audio REC.m4a --slides A.pdf B.pdf \
      --windows 600-720 900-1020            # development windows (seconds)
  python scripts/run_explain.py ... --q5    # the pre-registered Q5 clips

Outputs (private): <dir>/q5/explain.json (or <dir>/q5/dev_explain.json) with both versions and the agent's trace.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

from lsa.agent import SlideIndex
from lsa.align import align, make_chunks
from lsa.audio import load_audio
from lsa.explain import explain_v2, plain_rewrite_v2
from lsa.review_agent import Listener, words_from_segments
from lsa.slides import load_slides
from lsa.terms import hotword_list


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--slides", nargs="+", required=True)
    ap.add_argument("--windows", nargs="*", default=[])
    ap.add_argument("--q5", action="store_true")
    ap.add_argument("--set", default="q5", help="clip set folder under --dir (q5, q5b, ...)")
    ap.add_argument("--tag", default="", help="suffix for the output file")
    ap.add_argument("--no-think", action="store_true")
    args = ap.parse_args()
    d = Path(args.dir)
    segs = json.loads((d / "whisper_large-v3.json").read_text(encoding="utf-8"))["segments"]
    words = words_from_segments(segs)
    slides, offset = [], 0
    for pdf in args.slides:
        deck = load_slides(pdf)
        slides += [replace(s, number=s.number + offset) for s in deck]
        offset += len(deck)
    terms = {t.lower() for t in hotword_list(slides, 400) if len(t) >= 4}
    alignment = align(make_chunks(segs), slides)
    by_num = {s.number: s for s in slides}

    def slides_for(a: float, b: float):
        ks = sorted({x.slide for x in alignment if x.chunk.end > a and x.chunk.start < b})
        nums = sorted({n for k in ks for n in (k - 1, k, k + 1) if n in by_num})
        return [by_num[n] for n in nums][:6]

    if args.q5:
        clips = json.loads((d / args.set / "clips.json").read_text(encoding="utf-8"))["clips"]
        windows = [(c["id"], c["start"], c["end"]) for c in clips]
        out_path = d / args.set / f"explain{args.tag}.json"
    else:
        windows = [(f"dev_{w}", *map(float, w.split("-"))) for w in args.windows]
        out_path = d / "q5" / "dev_explain.json"

    listener = Listener(load_audio(args.audio))
    index = SlideIndex(slides)
    results = {}
    for wid, a, b in windows:
        ws = [w for w in words if a <= w.start < b]
        sl = slides_for(a, b)
        A = explain_v2(ws, sl, listener, terms, think=not args.no_think)
        B = plain_rewrite_v2(ws, sl, think=not args.no_think)
        results[wid] = {"start": a, "end": b, "agent": A.to_dict(), "plain": B.to_dict(),
                        "slides": [f"{s.number} {s.title[:40]}" for s in sl]}
        print(f"{wid}: agent {len(A.sentences)} sentences in {A.seconds}s "
              f"(steps: {[t['step'] for t in A.trace]}), plain {len(B.sentences)} in {B.seconds}s", flush=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
