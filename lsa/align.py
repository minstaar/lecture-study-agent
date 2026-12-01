"""Align transcript chunks to slides: text retrieval + a monotonic path through the deck.

1. Retrieval: TF-IDF similarity between each ~20 s chunk of transcript and each slide
   (title counted twice). This is the "R" in the RAG step that feeds slide text to
   the corrector.
2. Path: lecturers mostly move forward through the deck, so a dynamic program picks
   one slide per chunk that maximises similarity minus a penalty for jumping. Going
   back is allowed but costly (lecturers sometimes return to a previous slide).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from lsa.slides import Slide


@dataclass
class Chunk:
    start: float
    end: float
    text: str


@dataclass
class Alignment:
    chunk: Chunk
    slide: int  # 1-based slide number in the deck list
    score: float
    candidates: list[tuple[int, float]]  # top slides by similarity alone


def make_chunks(segments: list, window: float = 20.0) -> list[Chunk]:
    """Group STT segments (objects or dicts with start/end/text) into ~window-second chunks."""
    out, cur, t0, t1 = [], [], None, None
    for s in segments:
        start, end, text = (s["start"], s["end"], s["text"]) if isinstance(s, dict) else (s.start, s.end, s.text)
        if t0 is None:
            t0 = start
        cur.append(text)
        t1 = end
        if t1 - t0 >= window:
            out.append(Chunk(t0, t1, " ".join(cur)))
            cur, t0 = [], None
    if cur:
        out.append(Chunk(t0, t1, " ".join(cur)))
    return out


def similarity(chunks: list[Chunk], slides: list[Slide]) -> np.ndarray:
    slide_docs = [f"{s.title} {s.title} {s.text}" for s in slides]
    vec = TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), sublinear_tf=True,
                          token_pattern=r"(?u)\b[A-Za-z][A-Za-z0-9_]+\b")
    vec.fit(slide_docs + [c.text for c in chunks])
    a = vec.transform([c.text for c in chunks])
    b = vec.transform(slide_docs)
    return (a @ b.T).toarray()


def align(chunks: list[Chunk], slides: list[Slide], skip_cost: float = 0.02,
          back_cost: float = 0.25, stay_bonus: float = 0.0) -> list[Alignment]:
    """Best slide sequence under forward-mostly movement (Viterbi over slides)."""
    sim = similarity(chunks, slides)
    n, m = sim.shape
    idx = np.arange(m)
    # transition cost from slide j (prev) to k (next)
    delta = idx[None, :] - idx[:, None]
    trans = np.where(delta >= 0, skip_cost * np.maximum(delta - 1, 0), back_cost + skip_cost * (-delta))
    trans = trans - stay_bonus * (delta == 0)
    score = sim[0].copy()
    back = np.zeros((n, m), dtype=int)
    for i in range(1, n):
        total = score[:, None] - trans  # prev j -> next k
        back[i] = total.argmax(axis=0)
        score = total.max(axis=0) + sim[i]
    path = [int(score.argmax())]
    for i in range(n - 1, 0, -1):
        path.append(int(back[i, path[-1]]))
    path.reverse()
    out = []
    for i, k in enumerate(path):
        top = np.argsort(sim[i])[::-1][:3]
        out.append(Alignment(chunks[i], slides[k].number, float(sim[i, k]),
                             [(slides[j].number, round(float(sim[i, j]), 3)) for j in top]))
    return out
