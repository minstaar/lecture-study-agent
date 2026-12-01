"""Extract per-slide text from a lecture PDF and repair broken ligatures.

Many lecture PDFs embed fonts whose ligature glyphs ("ti", "tt", "ft", ...) do not
map back to the right characters, so text extraction yields words like
"dicSonaries", "notaAon", "!mer", "Ayer" (After) or "oien" (often).
Slide text is the main source of domain terms for STT hints and correction, so we
repair those words before using them.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, asdict
from functools import lru_cache
from pathlib import Path

import pymupdf

# Sequences a broken ligature glyph usually stands for.
_LIGATURES = ("ti", "tt", "ft", "fi", "fl", "ff", "ffi", "ffl", "tti", "tf", "th")
# Lowercase letters seen standing in for a ligature glyph ("Ayer" = After,
# "oien" = often, "avributed" = attributed). Other lowercase letters are never
# replaced, so identifiers such as "mult" stay as they are.
_LOWER_SUSPECTS = set("yiv")
_WORD = re.compile(r"[A-Za-z0-9!]+")
_FOOTER = re.compile(r"^\s*6\.0001 LECTURE \d+\s*$|^\s*\d+\s*$")
_BULLETS = "•◦§▪–"


@dataclass
class Slide:
    number: int  # 1-based, same as the PDF page number
    title: str
    text: str

    def to_dict(self) -> dict:
        return asdict(self)


@lru_cache(maxsize=200_000)
def _zipf(word: str) -> float:
    from wordfreq import zipf_frequency

    return zipf_frequency(word.lower(), "en")


def _candidate_positions(word: str, base: float) -> list[int]:
    pos = []
    for i, ch in enumerate(word):
        if ch.isdigit() or ch == "!" or (ch.isupper() and i > 0):
            pos.append(i)
        elif base < 3.0 and (ch.lower() in _LOWER_SUSPECTS or (i == 0 and ch.isupper())):
            pos.append(i)
    return pos


def _recase(cand: str, word: str) -> str:
    return cand[0].upper() + cand[1:] if word[0].isupper() else cand


def repair_word(word: str, prefer: dict[str, str] | None = None) -> tuple[str, tuple[str, str] | None]:
    """Return (repaired word, (glyph, ligature) used or None).

    A word is only changed when replacing one character with a ligature sequence
    yields a clearly more common English word, so code identifiers and ordinary
    words are left alone. `prefer` maps a glyph to the ligature it stood for
    elsewhere in the same deck; a font tends to break the same way everywhere.
    """
    if len(word) < 3 or word.isupper() or word.isdigit():
        return word, None
    if re.fullmatch(r"\d+(st|nd|rd|th|s|x|d|k|gb|mb|kb|ms)", word, re.I):
        return word, None  # ordinals and units: "1st", "64GB", "10x"
    base = _zipf(word)
    suspicious = any(c.isdigit() or c == "!" for c in word) or bool(re.search(r"[a-z][A-Z]", word))
    # A capital at the start that this deck uses as a broken glyph ("Smes" = times).
    glyph_initial = bool(prefer) and word[0].isupper() and word[0] in prefer and word[1:].islower()
    if re.search(r"[0-9!](?=[a-z])", word):
        base = 0.0  # "!me" is not the word "me"; the frequency list ignores punctuation
    if base >= 3.0 and not suspicious and not glyph_initial:
        return word, None
    positions = _candidate_positions(word, base)
    if glyph_initial and 0 not in positions:
        positions.insert(0, 0)

    if prefer:
        for i in positions:
            lig = prefer.get(word[i])
            if lig:
                cand = word[:i] + lig + word[i + 1 :]
                # the same glyph may appear more than once ("Mul!plica!on")
                if not word[i].isalpha() or word[i].isupper():
                    rest = cand[i + len(lig):]
                    rest = re.sub(rf"{re.escape(word[i])}(?=[a-z])", lig, rest) if not rest.endswith(word[i]) or word[i] != "!" else rest
                    cand = cand[: i + len(lig)] + rest
                cand = cand.lower()
                score = _zipf(cand)
                # Strong evidence (digit, "!", mid-word capital) lets rarer words through.
                need = 0.5 if suspicious else max(2.5, base + 1.5)
                if score >= need and score > base:
                    return (cand if i == 0 else _recase(cand, word)), (word[i], lig)

    best, best_score, used = word, base, None
    for i in positions:
        for lig in _LIGATURES:
            cand = (word[:i] + lig + word[i + 1 :]).lower()
            score = _zipf(cand)
            if score > best_score:
                best, best_score, used = cand, score, (word[i], lig)
    margin = 1.0 if suspicious else 2.0
    floor = 2.0 if suspicious else 3.0
    if used and best_score >= floor and best_score - base >= margin:
        return _recase(best, word), used
    return word, None


def repair_text(text: str, prefer: dict[str, str] | None = None) -> str:
    text = unicodedata.normalize("NFKC", text)
    return _WORD.sub(lambda m: repair_word(m.group(0), prefer)[0], text)


def learn_glyph_map(lines: list[str]) -> dict[str, str]:
    """Learn which ligature each broken glyph stands for in one deck.

    Only clear-cut repairs (non-letter glyphs, mid-word capitals) are counted.
    """
    from collections import Counter

    votes: dict[str, Counter] = {}
    for ln in lines:
        for w in _WORD.findall(unicodedata.normalize("NFKC", ln)):
            _, used = repair_word(w)
            if used and not used[0].islower():
                votes.setdefault(used[0], Counter())[used[1]] += 1
    return {g: c.most_common(1)[0][0] for g, c in votes.items() if c.most_common(1)[0][1] >= 2}


def _clean_lines(raw: str) -> list[str]:
    out = []
    for ln in raw.splitlines():
        ln = ln.strip().strip(_BULLETS).strip()
        if not ln or _FOOTER.match(ln):
            continue
        out.append(ln)
    return out


def load_slides(pdf: str | Path, repair: bool = True) -> list[Slide]:
    doc = pymupdf.open(str(pdf))
    pages = [_clean_lines(page.get_text()) for page in doc]
    glyphs = learn_glyph_map([ln for p in pages for ln in p]) if repair else {}
    slides = []
    for i, lines in enumerate(pages):
        if repair:
            lines = [repair_text(ln, glyphs) for ln in lines]
        title = " ".join(lines[:2]) if lines and lines[0].isupper() and len(lines) > 1 and lines[1].isupper() else (lines[0] if lines else "")
        slides.append(Slide(i + 1, title, "\n".join(lines)))
    return slides


def render_slide(pdf: str | Path, number: int, dpi: int = 110) -> bytes:
    """PNG bytes of one slide, for vision-based checks."""
    doc = pymupdf.open(str(pdf))
    return doc[number - 1].get_pixmap(dpi=dpi).tobytes("png")
