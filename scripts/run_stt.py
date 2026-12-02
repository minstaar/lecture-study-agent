"""Transcribe the evaluation lectures under several conditions.

Conditions:
  model : large-v3 (best available) / small (a weaker model standing in for harder audio)
  hint  : none / slides (hotwords taken from the lecture's slide deck)

Output: data/work/ocw-6.0001/lecNN/stt/<model>__<hint>.json
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from lsa.audio import load_audio
from lsa.slides import load_slides
from lsa.stt import to_json, transcribe
from lsa.terms import hotword_list

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ocw-6.0001"
WORK = ROOT / "data" / "work" / "ocw-6.0001"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lectures", type=int, nargs="+", default=[1, 6, 10])
    ap.add_argument("--models", nargs="+", default=["large-v3", "small"])
    ap.add_argument("--hints", nargs="+", default=["none", "slides"])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-condition", action="store_true",
                    help="do not feed the previous text to the decoder (saved as hint 'none-nocond')")
    args = ap.parse_args()

    for lec in args.lectures:
        name = f"lec{lec:02d}"
        audio = load_audio(RAW / name / "video.mp4")
        slides = load_slides(RAW / name / "slides.pdf")
        for model in args.models:
            for hint in args.hints:
                tag = hint + ("-nocond" if args.no_condition else "")
                out = WORK / name / "stt" / f"{model}__{tag}.json"
                if out.exists() and not args.force:
                    print(f"{name} {model} {hint}: exists")
                    continue
                hot = hotword_list(slides) if hint == "slides" else None
                t0 = time.time()
                segs = transcribe(audio, model=model, hotwords=hot, condition_on_previous_text=not args.no_condition)
                secs = time.time() - t0
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(json.dumps({"model": model, "hint": tag, "hotwords": hot,
                                           "seconds": round(secs, 1), "segments": to_json(segs)},
                                          ensure_ascii=False), encoding="utf-8")
                print(f"{name} {model} {hint}: {len(segs)} segments in {secs:.0f}s", flush=True)


if __name__ == "__main__":
    main()
