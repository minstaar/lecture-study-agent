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
    p.add_argument("--model", default="large-v3")
    s = sub.add_parser("sections")
    s.add_argument("--workdir", required=True)
    e = sub.add_parser("export")
    e.add_argument("--workdir", required=True)
    args = ap.parse_args()
    if args.cmd == "prepare":
        meta = prepare(args.audio, args.slides, args.workdir, args.model)
        print(f"prepared: {meta['duration'] / 60:.1f} min, {len(meta['sections'])} sections -> {args.workdir}")
    elif args.cmd == "sections":
        for s in Lecture(args.workdir).sections():
            print(f"{s['id']:3d} {s['time']} slide {s['slide']:3d} low-conf {s['low_confidence_words']:3d}  {s['title'][:60]}")
    elif args.cmd == "export":
        print(Lecture(args.workdir).export())


if __name__ == "__main__":
    main()
