"""Parse Clova Note transcript exports.

Format (exported .txt):

    <title>
    2026.01.05 월 오전 10:00 ・ 72분 8초
    <owner name>

    참석자 1 00:00
    utterance line(s)

    참석자 1 00:19
    ...
    clovanote.naver.com

Each "speaker mm:ss" (or h:mm:ss) header starts a cue; a cue ends where the next
one starts. The header block (title, date, owner name) is dropped.
"""

from __future__ import annotations

import re
from pathlib import Path

from lsa.vtt import Cue

_HEAD = re.compile(r"^(?P<speaker>\S.*?)\s+(?:(?P<h>\d+):)?(?P<m>\d{1,2}):(?P<s>\d{2})\s*$")


def parse_clova(path: str | Path, total_seconds: float | None = None) -> list[Cue]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    starts: list[tuple[float, list[str]]] = []
    for ln in lines:
        m = _HEAD.match(ln.strip())
        if m and ("참석자" in m.group("speaker") or "Speaker" in m.group("speaker")):
            t = int(m.group("h") or 0) * 3600 + int(m.group("m")) * 60 + int(m.group("s"))
            starts.append((float(t), []))
        elif starts and ln.strip() and not ln.strip().startswith("clovanote.naver.com"):
            starts[-1][1].append(ln.strip())
    if not starts:
        # Some exports have no speaker/time headers (one long paragraph). Split into
        # ~90-word pieces with approximate times (~35 s each) so the rest still works.
        words = " ".join(ln.strip() for ln in lines if ln.strip() and "clovanote.naver.com" not in ln).split()
        size = 90
        return [Cue(i / size * 35.0, (i / size + 1) * 35.0, " ".join(words[i:i + size]))
                for i in range(0, len(words), size)]
    cues = []
    for i, (t, body) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else (total_seconds or t + 20.0)
        cues.append(Cue(t, end, " ".join(body)))
    return [c for c in cues if c.text]


def text_between(cues: list[Cue], t0: float, t1: float) -> str:
    """Text of cues overlapping [t0, t1). Clova cues are long, so edges are approximate."""
    return " ".join(c.text for c in cues if c.end > t0 and c.start < t1)
