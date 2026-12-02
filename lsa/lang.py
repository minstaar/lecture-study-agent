"""Language-dependent text units: what counts as a content word.

English keeps the word pattern the alignment was tuned and evaluated with (OCW: 76.5% exact). Character
n-grams were tried as a language-free replacement and dropped to 57.4% on the same lectures, and plain
Unicode words to 73.5%, so English is not changed.

Korean attaches particles and endings to words ("모델은", "모델을"), so whole words rarely match between
the speech and the slides. Korean text is split into morphemes (kiwipiepy) and only nouns, foreign
(Latin) words and numbers are kept. Korean lectures mix in English terms ("Q-learning"), which are kept
as Latin words.
"""

from __future__ import annotations

import re
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer

_HANGUL = re.compile(r"[가-힣]")
_KO_KEEP = {"NNG", "NNP", "SL", "SN", "SH", "XR"}


def is_korean(language: str | None) -> bool:
    return (language or "").lower().startswith("ko")


def has_hangul(text: str) -> bool:
    return bool(_HANGUL.search(text))


@lru_cache(maxsize=1)
def _kiwi():
    from kiwipiepy import Kiwi

    return Kiwi()


def ko_units(text: str) -> list[str]:
    """Nouns, Latin words and numbers of a Korean (or mixed) text, lowercased."""
    return [t.form.lower() for t in _kiwi().tokenize(text) if t.tag in _KO_KEEP]


def vectorizer(language: str | None = "en", stop_words: bool = True) -> TfidfVectorizer:
    if is_korean(language):
        return TfidfVectorizer(analyzer=lambda s: _with_bigrams(ko_units(s)), sublinear_tf=True)
    return TfidfVectorizer(lowercase=True, stop_words="english" if stop_words else None, ngram_range=(1, 2),
                           sublinear_tf=True, token_pattern=r"(?u)\b[A-Za-z][A-Za-z0-9_]+\b")


def _with_bigrams(units: list[str]) -> list[str]:
    return units + [a + " " + b for a, b in zip(units, units[1:])]
