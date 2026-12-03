"""Command line.

  python -m lsa.cli prepare --audio REC.m4a --slides A.pdf B.pdf --workdir DIR   transcribe + align (GPU, minutes)
  python -m lsa.cli sections --workdir DIR                                         list sections
  python -m lsa.cli export --workdir DIR                                           write study_notes.md
"""

from __future__ import annotations

import argparse
import json

from lsa.lecture import Lecture, prepare


def main() -> None:
    ap = argparse.ArgumentParser(prog="lsa")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--audio", required=True)
    p.add_argument("--slides", nargs="+", required=True)
    p.add_argument("--workdir", required=True)
    p.add_argument("--model", default="large-v3",
                   help="Whisper model. Without an NVIDIA GPU the CPU is used (int8); large-v3-turbo is much faster there")
    p.add_argument("--language", default="en", help="lecture language: en, ko, ... or auto")
    s = sub.add_parser("sections")
    s.add_argument("--workdir", required=True)
    e = sub.add_parser("export")
    e.add_argument("--workdir", required=True)
    args = ap.parse_args()
    if args.cmd == "prepare":
        from lsa.stt import device

        dev, ctype = device()
        hint = ""
        if dev == "cpu":  # 5 min clip, 12-thread CPU: large-v3 0.9x-1.8x the audio length (two runs), turbo 0.37x
            hint = " - about 1-2x the audio length" + ("; --model large-v3-turbo takes about a third"
                                                       if args.model == "large-v3" else "")
        print(f"Whisper {args.model} on {dev} ({ctype})" + hint)
        lang = None if args.language == "auto" else args.language
        meta = prepare(args.audio, args.slides, args.workdir, args.model, lang)
        print(f"prepared: {meta['duration'] / 60:.1f} min, {len(meta['sections'])} sections -> {args.workdir}")
    elif args.cmd == "sections":
        for s in Lecture(args.workdir).sections():
            print(f"{s['id']:3d} {s['time']} slide {s['slide']:3d} low-conf {s['low_confidence_words']:3d}  {s['title'][:60]}")
    elif args.cmd == "export":
        print(Lecture(args.workdir).export())


if __name__ == "__main__":
    main()
