"""Slide-alignment gold labels: resolve caption phrases to timestamps.

A label marks where a slide starts by quoting the first caption words spoken on it
(`starts_with`). Quoting text instead of typing timestamps keeps the labels
readable and checkable, and this module turns them into time ranges.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from lsa.vtt import Cue


@dataclass
class GoldSegment:
    slides: list[int]
    start: float
    end: float
    starts_with: str
    confidence: str


def _norm_with_map(cues: list[Cue]) -> tuple[str, list[int]]:
    """Normalised lecture text and, for each character, the index of its cue."""
    chars: list[str] = []
    owner: list[int] = []
    for i, c in enumerate(cues):
        for ch in c.text.lower() + " ":
            ch = ch if ch.isalnum() else " "
            if ch == " " and chars and chars[-1] == " ":
                continue
            chars.append(ch)
            owner.append(i)
    return "".join(chars), owner


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^0-9a-z]", " ", s.lower())).strip()


def resolve(labels: dict, cues: list[Cue]) -> list[GoldSegment]:
    text, owner = _norm_with_map(cues)
    segs: list[GoldSegment] = []
    pos = 0
    for lab in labels["segments"]:
        needle = _norm(lab["starts_with"])
        hit = text.find(needle, pos)
        if hit < 0:
            raise ValueError(f"phrase not found after previous label: {lab['starts_with']!r}")
        if text.find(needle, hit + 1) >= 0 and text.find(needle, hit + 1) < len(text):
            pass  # later repeats are fine: labels are matched in order
        cue = cues[owner[hit]]
        # if the phrase starts mid-cue, interpolate inside the cue by character share
        cue_start_char = owner.index(owner[hit])
        cue_chars = sum(1 for o in owner if o == owner[hit])
        frac = (hit - cue_start_char) / max(cue_chars, 1)
        start = cue.start + frac * (cue.end - cue.start)
        segs.append(GoldSegment(lab["slides"], round(start, 2), 0.0, lab["starts_with"], lab.get("confidence", "high")))
        pos = hit + len(needle)
    for a, b in zip(segs, segs[1:]):
        a.end = b.start
    segs[-1].end = cues[-1].end
    return segs


def load(path: str | Path, cues: list[Cue]) -> list[GoldSegment]:
    return resolve(json.loads(Path(path).read_text(encoding="utf-8")), cues)


def slide_at(segs: list[GoldSegment], t: float) -> list[int] | None:
    for s in segs:
        if s.start <= t < s.end:
            return s.slides
    return None
