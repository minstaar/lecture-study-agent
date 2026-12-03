"""Command line.

  python -m lsa.cli prepare --pick-files                                           choose files on Windows
  python -m lsa.cli prepare --audio REC.m4a --slides A.pdf B.pdf --workdir DIR       transcribe + align
  python -m lsa.cli sections --workdir DIR                                           list sections
  python -m lsa.cli export --workdir DIR                                             write study_notes.md
"""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import mkdtemp

from lsa.lecture import Lecture, prepare


def pick_lecture_files() -> tuple[str, list[str], str] | None:
    from tkinter import Tk, filedialog, simpledialog

    root = Tk()
    root.withdraw()
    try:
        audio = filedialog.askopenfilename(
            parent=root, title="강의 녹음 선택",
            filetypes=[("녹음 및 동영상", ("*.m4a", "*.mp3", "*.wav", "*.aac", "*.flac", "*.mp4", "*.mkv", "*.webm")), ("모든 파일", "*")],
        )
        if not audio:
            return None
        slides = filedialog.askopenfilenames(
            parent=root, title="강의자료 선택 (여러 PDF는 파일명 순서로 처리합니다)",
            filetypes=[("PDF", "*.pdf")],
        )
        if not slides:
            return None
        language = simpledialog.askstring(
            "강의 언어", "녹음에서 쓰는 언어를 입력하세요. 한국어는 ko, 영어는 en입니다.",
            initialvalue="ko", parent=root,
        )
        if not language or not language.strip():
            return None
        return audio, sorted(slides, key=lambda path: Path(path).name.casefold()), language.strip().lower()
    finally:
        root.destroy()


def main() -> None:
    ap = argparse.ArgumentParser(prog="lsa")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--pick-files", action="store_true", help="Select a recording and PDFs in file dialogs")
    p.add_argument("--audio")
    p.add_argument("--slides", nargs="+")
    p.add_argument("--workdir")
    p.add_argument("--model", help="Whisper model (default: large-v3, or large-v3-turbo in the file picker on CPU)")
    p.add_argument("--language", default="en", help="lecture language: en, ko, ... or auto (manual file arguments)")
    s = sub.add_parser("sections")
    s.add_argument("--workdir", required=True)
    e = sub.add_parser("export")
    e.add_argument("--workdir", required=True)
    args = ap.parse_args()
    if args.cmd == "prepare":
        from lsa.stt import device

        audio, slides, workdir, language = args.audio, args.slides, args.workdir, args.language
        if args.pick_files:
            if audio or slides or workdir:
                p.error("--pick-files cannot be combined with --audio, --slides, or --workdir")
            selection = pick_lecture_files()
            if selection is None:
                print("강의 준비를 취소했습니다.")
                return
            audio, slides, language = selection
            private = Path("data/private")
            private.mkdir(parents=True, exist_ok=True)
            name = Path(mkdtemp(prefix="lecture-", dir=private)).name
            workdir = (private / name).as_posix()
        elif not (audio and slides and workdir):
            p.error("provide --audio, --slides, and --workdir, or use --pick-files")

        dev, ctype = device()
        model = args.model or ("large-v3-turbo" if args.pick_files and dev == "cpu" else "large-v3")
        print(f"Whisper {model} on {dev} ({ctype}) -> {workdir}", flush=True)
        meta = prepare(audio, slides, workdir, model, None if language == "auto" else language)
        print(f"prepared: {meta['duration'] / 60:.1f} min, {len(meta['sections'])} sections -> {workdir}")
        if args.pick_files:
            print(f'준비 완료. 에이전트에게 "{workdir} 강의를 열어 줘"라고 요청하세요.')
    elif args.cmd == "sections":
        for s in Lecture(args.workdir).sections():
            print(f"{s['id']:3d} {s['time']} slide {s['slide']:3d} low-conf {s['low_confidence_words']:3d}  {s['title'][:60]}")
    elif args.cmd == "export":
        print(Lecture(args.workdir).export())


if __name__ == "__main__":
    main()
