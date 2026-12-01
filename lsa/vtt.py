"""Parse WebVTT captions into timed cues.

Used for the human-made reference transcript (MIT OCW captions). The OCW captions
start with a fixed license/donation notice and prefix speaker turns with
"NAME:" labels; both are removed so the text matches what was said in class.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from pathlib import Path

_TS = re.compile(r"(\d+):(\d{2}):(\d{2})\.(\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})\.(\d{3})")
_SPEAKER = re.compile(r"^(?:[A-Z][A-Z.'-]*(?: [A-Z][A-Z.'-]*)*):\s*")


@dataclass
class Cue:
    start: float
    end: float
    text: str
    speaker_change: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


def _seconds(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def parse_vtt(path: str | Path, drop_preamble: bool = True) -> list[Cue]:
    """Return cues in time order.

    drop_preamble: drop every cue before the first speaker label. On OCW this is
    the recorded "The following content is provided under a Creative Commons
    license..." notice, which is not part of the lecture.
    """
    text = Path(path).read_text(encoding="utf-8")
    cues: list[Cue] = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = [ln for ln in block.strip().split("\n") if ln.strip()]
        ts_idx = next((i for i, ln in enumerate(lines) if _TS.search(ln)), None)
        if ts_idx is None:
            continue
        m = _TS.search(lines[ts_idx])
        start = _seconds(*m.groups()[:4])
        end = _seconds(*m.groups()[4:])
        body = " ".join(ln.strip() for ln in lines[ts_idx + 1 :])
        body = re.sub(r"<[^>]+>", "", body)  # inline tags like <c> or <v Name>
        speaker = bool(_SPEAKER.match(body))
        body = _SPEAKER.sub("", body).strip()
        cues.append(Cue(start, end, body, speaker))

    if drop_preamble:
        first = next((i for i, c in enumerate(cues) if c.speaker_change), 0)
        cues = cues[first:]
    return [c for c in cues if c.text]


def cues_text(cues: list[Cue]) -> str:
    return " ".join(c.text for c in cues)
