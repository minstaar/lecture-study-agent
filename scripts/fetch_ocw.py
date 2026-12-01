"""Download MIT OCW 6.0001 (Fall 2016) lecture materials used for the evaluation set.

For each lecture this fetches:
  - slides.pdf      : the lecture slide deck
  - captions.vtt    : human-made captions with timestamps (reference transcript)
  - transcript.pdf  : human-made transcript PDF (same text, no timestamps)
  - video.mp4       : the classroom recording (300k version, audio source for STT)

Materials are (c) MIT, licensed CC BY-NC-SA 4.0. They are NOT committed to this
repository; run this script to reproduce the evaluation data locally.

Usage:
  python scripts/fetch_ocw.py --lectures 1 6 10 --dry-run
  python scripts/fetch_ocw.py --lectures 1 6 10
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

OCW = "https://ocw.mit.edu"
COURSE = "/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016"
UA = {"User-Agent": "lecture-study-agent/0.1 (research; non-commercial)"}
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "ocw-6.0001"


def get(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", errors="replace")


def head_size(url: str) -> int | None:
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            n = r.headers.get("Content-Length")
            return int(n) if n else None
    except Exception:
        return None


def absolute(href: str) -> str:
    return href if href.startswith("http") else OCW + href


def resolve(lecture: int) -> dict[str, str]:
    """Find the file URLs for one lecture by reading its OCW resource pages."""
    gallery = get(f"{OCW}{COURSE}/video_galleries/lecture-videos/")
    m = re.search(rf'{re.escape(COURSE)}/resources/lecture-{lecture}-[a-z0-9-]+/', gallery)
    if not m:
        raise RuntimeError(f"lecture {lecture}: video page not found")
    video_page = get(OCW + m.group(0))
    slide_page = get(f"{OCW}{COURSE}/resources/mit6_0001f16_lec{lecture}/")

    def find(html: str, pattern: str, what: str) -> str:
        hit = re.search(pattern, html)
        if not hit:
            raise RuntimeError(f"lecture {lecture}: {what} not found")
        return absolute(hit.group(0))

    return {
        "page": OCW + m.group(0),
        "slides.pdf": find(slide_page, rf'{re.escape(COURSE)}/[0-9a-f]+_MIT6_0001F16_Lec{lecture}\.pdf', "slides"),
        "captions.vtt": find(video_page, rf'{re.escape(COURSE)}/[0-9a-f]+_[A-Za-z0-9_-]+\.vtt', "captions"),
        "transcript.pdf": find(video_page, rf'{re.escape(COURSE)}/[0-9a-f]+_[A-Za-z0-9_-]+\.pdf', "transcript"),
        "video.mp4": find(video_page, r'https://archive\.org/download/[^"\'\s<>]+_300k\.mp4', "video"),
    }


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    tmp.replace(dest)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lectures", type=int, nargs="+", default=[1, 6, 10])
    ap.add_argument("--dry-run", action="store_true", help="only list URLs and sizes")
    args = ap.parse_args()

    total = 0
    for lec in args.lectures:
        files = resolve(lec)
        lec_dir = OUT / f"lec{lec:02d}"
        print(f"lecture {lec}: {files['page']}")
        for name, url in files.items():
            if name == "page":
                continue
            size = head_size(url)
            total += size or 0
            mb = f"{size / 1e6:7.1f} MB" if size else "   ?    "
            print(f"  {name:15s} {mb}  {url}")
            if not args.dry_run:
                dest = lec_dir / name
                if dest.exists() and size and dest.stat().st_size == size:
                    continue
                download(url, dest)
        if not args.dry_run:
            (lec_dir / "source.json").write_text(json.dumps(files, indent=2), encoding="utf-8")
    print(f"total: {total / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
