"""Find which slide is on screen in a lecture video by matching frames to slide images.

OCW lecture videos sometimes cut from the camera to a full-screen capture of the
slide being presented. Matching those frames against rendered PDF pages gives
timestamp -> slide observations that do not depend on the transcript at all, so
they can check slide-alignment labels independently of any language model.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import av
import numpy as np
import pymupdf
from PIL import Image

SIZE = (64, 48)  # 4:3, matches both the 480x360 video and the slide pages


@dataclass
class Observation:
    time: float
    slide: int
    score: float
    margin: float  # how much better than the second-best slide


def _content_box(img: Image.Image) -> Image.Image:
    """Crop to the slide's ink (text and figures), ignoring everything around it.

    The same slide differs between the PDF and the video in page size, white
    margins, black pillarbox bars and the footer bar, so we compare only the
    region that holds the slide's content:
      1. drop the bottom 12% (footer bar),
      2. drop dark bars at the edges (pillarbox / letterbox),
      3. crop to the bounding box of dark "ink" pixels.
    """
    g = np.asarray(img.convert("L"), dtype=np.float32)
    g = g[: int(g.shape[0] * 0.88)]
    cols = np.where(g.mean(axis=0) > 60)[0]
    rows = np.where(g.mean(axis=1) > 60)[0]
    if len(cols) < 10 or len(rows) < 10:
        return img
    x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    body = g[y0:y1, x0:x1]
    ink = body < 150
    ic, ir = np.where(ink.any(axis=0))[0], np.where(ink.any(axis=1))[0]
    if len(ic) < 5 or len(ir) < 5:
        return img
    return img.crop((int(x0 + ic[0]), int(y0 + ir[0]), int(x0 + ic[-1] + 1), int(y0 + ir[-1] + 1)))


def _vec(img: Image.Image, crop: bool = False) -> np.ndarray:
    if crop:
        img = _content_box(img)
    a = np.asarray(img.convert("L").resize(SIZE, Image.BILINEAR), dtype=np.float32).ravel()
    a -= a.mean()
    n = np.linalg.norm(a)
    return a / n if n > 0 else a


def slide_vectors(pdf: str | Path) -> np.ndarray:
    doc = pymupdf.open(str(pdf))
    vecs = []
    for page in doc:
        pix = page.get_pixmap(dpi=40)
        # some decks are exported with black margins around the slide, so crop those too
        vecs.append(_vec(Image.frombytes("RGB", (pix.width, pix.height), pix.samples), crop=True))
    return np.stack(vecs)


def observe(video: str | Path, pdf: str | Path, every: float = 1.0,
            min_score: float = 0.80, min_margin: float = 0.04) -> list[Observation]:
    """Return one observation per sampled frame that clearly shows a slide."""
    slides = slide_vectors(pdf)
    out: list[Observation] = []
    with av.open(str(video)) as c:
        stream = c.streams.video[0]
        stream.thread_type = "AUTO"
        next_t = 0.0
        for frame in c.decode(stream):
            t = float(frame.pts * stream.time_base)
            if t < next_t:
                continue
            next_t = t + every
            sims = slides @ _vec(frame.to_image(), crop=True)
            order = np.argsort(sims)[::-1]
            best, second = float(sims[order[0]]), float(sims[order[1]])
            if best >= min_score and best - second >= min_margin:
                out.append(Observation(round(t, 2), int(order[0]) + 1, round(best, 3), round(best - second, 3)))
    return out
