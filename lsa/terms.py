"""Pick domain terms from slide text.

A slide word counts as a domain term when it is uncommon in everyday English
(word frequency) or looks like code (camelCase, snake_case). These are the words
STT gets wrong most often and the words a student most needs to see correctly.
"""

from __future__ import annotations

import re
from collections import Counter

from lsa.slides import Slide, _zipf

_TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_]*[A-Za-z0-9]|[A-Za-z]{3,}")
_BOILERPLATE = re.compile(r"ocw\.mit\.edu|For information about citing|Terms of Use", re.I)
_STOP = {"the", "and", "for", "with", "that", "this", "are", "you", "not", "can", "use", "def", "return",
         "else", "elif", "while", "print", "true", "false", "none", "range", "len", "str", "int", "float"}


def is_code_like(tok: str) -> bool:
    return "_" in tok or bool(re.search(r"[a-z][A-Z]", tok))


def slide_terms(slides: list[Slide], max_zipf: float = 4.0) -> Counter:
    """Count of each term over the deck, keyed by its original spelling."""
    counts: Counter = Counter()
    for s in slides:
        if _BOILERPLATE.search(s.text):  # license / credits page
            continue
        for line in s.text.splitlines():
            if "courtesy" in line.lower() or "©" in line:
                continue
            for tok in _TOKEN.findall(line):
                if tok.isupper():
                    tok = tok.lower()  # slide titles are in capitals
                low = tok.lower()
                if low in _STOP or len(low) < 3:
                    continue
                if is_code_like(tok) or _zipf(low) < max_zipf:
                    counts[tok] += 1
    return counts


def hotword_list(slides: list[Slide], limit: int = 60) -> list[str]:
    """Terms to bias STT towards: most used in the deck first, rarer words breaking ties."""
    counts = slide_terms(slides)
    ranked = sorted(counts, key=lambda t: (-counts[t], _zipf(t.lower()), t))
    seen, out = set(), []
    for t in ranked:
        if t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
        if len(out) >= limit:
            break
    return out


def eval_vocabulary(slides: list[Slide]) -> set[str]:
    """Normalised unigrams used to score term accuracy (see lsa.metrics.normalize)."""
    from lsa.metrics import normalize

    vocab = set()
    for t in slide_terms(slides):
        # identifiers are split by normalize(); keep only their uncommon parts
        # ("mult_iter" -> mult, iter; "course_list" -> nothing)
        for w in normalize(t).split():
            if len(w) >= 3 and w not in _STOP and _zipf(w) < 4.0:
                vocab.add(w)
    return vocab
