"""Re-render saved explanation-layer outputs with the current marking rules (no model call).

  python scripts/rerender_explain.py --dir data/private/cv/1119 --file q5b/explain_v4.json --slides A.pdf B.pdf
Writes <file stem>_rerendered.json next to the input.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

from lsa.align import align, make_chunks
from lsa.explain import lecture_vocabulary, render_piece
from lsa.slides import load_slides
from lsa.terms import hotword_list


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--file", required=True)
    ap.add_argument("--slides", nargs="+", required=True)
    args = ap.parse_args()
    d = Path(args.dir)
    segs = json.loads((d / "whisper_large-v3.json").read_text(encoding="utf-8"))["segments"]
    slides, offset = [], 0
    for pdf in args.slides:
        deck = load_slides(pdf)
        slides += [replace(s, number=s.number + offset) for s in deck]
        offset += len(deck)
    terms = {t.lower() for t in hotword_list(slides, 400) if len(t) >= 4}
    alignment = align(make_chunks(segs), slides)
    by_num = {s.number: s for s in slides}
    src = d / args.file
    res = json.loads(src.read_text(encoding="utf-8"))
    for cid, r in res.items():
        ks = sorted({x.slide for x in alignment if x.chunk.end > r["start"] and x.chunk.start < r["end"]})
        here = [by_num[n] for n in sorted({n for k in ks for n in (k - 1, k, k + 1) if n in by_num})][:6]
        domain = lecture_vocabulary(here, terms)
        heard_by_start = {round(t["start"], 1): t.get("heard", "") for t in r["agent"]["trace"] if t["step"] == "listen_again"}
        new = []
        for s in r["agent"]["sentences"]:
            heard = s.get("heard", heard_by_start.get(s["start"], ""))
            data = {"text": s["model_text"], "decisions": s["decisions"], "notes": s["notes"]}
            piece = render_piece(data, s["raw"], heard, domain, s["start"])
            piece.update({"start": s["start"], "end": s["end"], "heard": heard})
            new.append(piece)
        r["agent"]["sentences"] = new
    out = src.with_name(src.stem + "_rerendered.json")
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
