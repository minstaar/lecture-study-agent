"""Copy the demo run (scripts/run_demo.sh) into docs/demo/ for publishing: the study notes, the tool-call trace and
the agent's own messages, with local paths removed and the name of a student called on in the lecture replaced.

  python scripts/publish_demo.py --workdir data/work/demo/lec01 --out docs/demo/ocw-6.0001-lec01
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# A student whose name the lecturer reads out (raffle winner): a private person, not part of the lecture content.
PRIVATE = [r"Lauren,? ?⟨?Zov\.?⟩?", r"Lauren", r"Zov", r"Z-O-V"]


def clean(text: str) -> str:
    for root in {str(ROOT), str(ROOT).replace("\\", "/")}:
        text = text.replace(root + "\\", "").replace(root + "/", "").replace(root, ".")
        text = text.replace(root.replace("\\", "\\\\") + "\\\\", "")  # inside JSON strings
    for pat in PRIVATE:
        text = re.sub(pat, "[수강생 이름]", text)
    return text


def add_lecture_sources(notes: str, workdir: Path) -> str:
    metadata = workdir / "lecture.json"
    if not metadata.is_file():
        return notes
    audio = json.loads(metadata.read_text(encoding="utf-8"))["audio"].replace("\\", "/")
    if not ("/" + audio).endswith("/data/raw/ocw-6.0001/lec01/video.mp4"):
        return notes

    sections = re.findall(r"^## \[(\d+:\d{2})–(\d+:\d{2})\] 슬라이드 (\d+):", notes, re.MULTILINE)
    if not sections:
        return notes
    start, _, first_slide = sections[0]
    end = sections[-1][1]
    minutes, seconds = map(int, start.split(":"))
    video = f"https://www.youtube.com/watch?v=nykOeWgQcHM&t={60 * minutes + seconds}s"
    slides = (
        "https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/"
        f"e921a690079369751bcce3e34da6c6ee_MIT6_0001F16_Lec1.pdf#page={first_slide}"
    )
    sources = (
        f"MIT OCW 6.0001 1강 *What is Computation?*의 {start}–{end} 구간입니다.\n\n"
        f"[**강의 영상 · {start}부터**]({video}) · [**강의 슬라이드 PDF · {first_slide}쪽부터**]({slides})\n"
    )
    return notes.replace("- 녹음: `video.mp4`\n", sources + "\n", 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", default="data/work/demo/lec01")
    ap.add_argument("--out", default="docs/demo/ocw-6.0001-lec01")
    args = ap.parse_args()
    wd, out = Path(args.workdir), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    notes = clean((wd / "study_notes.md").read_text(encoding="utf-8"))
    (out / "study_notes.md").write_text(add_lecture_sources(notes, wd), encoding="utf-8")
    (out / "trace.jsonl").write_text(clean((wd / "trace.jsonl").read_text(encoding="utf-8")), encoding="utf-8")
    msgs, head = [], ""
    for line in (wd / "agent.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if d.get("type") == "assistant":  # Claude Code stream-json
            msgs += [c["text"] for c in d["message"]["content"] if c.get("type") == "text"]
        if d.get("type") == "result":
            head = (f"턴 {d['num_turns']}번, {d['duration_ms'] / 60000:.1f}분, "
                    f"API 비용 환산 ${d['total_cost_usd']:.2f}")
        it = d.get("item") or {}
        if d.get("type") == "item.completed" and it.get("type") == "agent_message":  # Codex --json
            msgs.append(it["text"])
        if d.get("type") == "turn.completed":
            u = d.get("usage", {})
            head = f"입력 토큰 {u.get('input_tokens', 0):,} (캐시 {u.get('cached_input_tokens', 0):,}), 출력 토큰 {u.get('output_tokens', 0):,}"
    body = ["# 에이전트가 쓴 메시지 (도구 호출 사이의 말과 마지막 보고)", "", head, ""]
    for m in msgs:
        body += ["---", "", m, ""]
    (out / "agent_messages.md").write_text(clean("\n".join(body)), encoding="utf-8")
    left = [p.name for p in out.iterdir() if re.search(r"Lauren|Zov|Users\\\\User|Users/User|C:\\\\Users",
                                                         p.read_text(encoding="utf-8"))]
    print(f"wrote {out}; files still containing a private name or local path: {left or 'none'}")


if __name__ == "__main__":
    main()
