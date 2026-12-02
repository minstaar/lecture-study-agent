"""Run the review agent (Q4) on the Whisper transcript inside the private evaluation clips.

Outputs (private): <dir>/review_agent/decisions.json  one record per candidate span, with its trace.
"""

from __future__ import annotations

import argparse
import json
import time
from dataclasses import replace
from pathlib import Path

from lsa.agent import SlideIndex
from lsa.align import align, make_chunks
from lsa.audio import load_audio
from lsa.review_agent import Listener, detect_spans, review_span, words_from_segments
from lsa.slides import load_slides
from lsa.terms import hotword_list


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--slides", nargs="+", required=True)
    args = ap.parse_args()
    d = Path(args.dir)
    meta = json.loads((d / "clips.json").read_text(encoding="utf-8"))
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

    def slides_at(t: float):
        k = next((x.slide for x in alignment if x.chunk.start <= t < x.chunk.end), alignment[-1].slide)
        return [by_num[n] for n in (k - 1, k, k + 1) if n in by_num]

    listener = Listener(load_audio(args.audio))
    index = SlideIndex(slides)
    spans = detect_spans(words, terms)
    out = []
    t0 = time.time()
    for clip in meta["clips"]:
        here = [s for s in spans if clip["start"] <= words[s.first].start < clip["end"]]
        for s in here:
            dc = review_span(s, words, slides_at(words[s.first].start), index, listener)
            out.append({"clip": clip["id"], "start": words[s.first].start, "text": s.text(words), **dc.to_dict()})
            print(f"{clip['id']} {words[s.first].start:7.1f} {s.text(words)[:30]!r:34} -> {dc.action}", flush=True)
    (d / "review_agent").mkdir(exist_ok=True)
    (d / "review_agent" / "decisions.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(out)} spans in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
