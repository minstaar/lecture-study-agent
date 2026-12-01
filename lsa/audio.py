"""Decode a recording into 16 kHz mono float32 audio for Whisper.

faster-whisper decodes files itself with PyAV, but its call uses an argument that
newer PyAV releases removed. Decoding here and passing the array avoids pinning
an old PyAV (which has no wheels for recent Python versions).
"""

from __future__ import annotations

from pathlib import Path

import av
import numpy as np

SAMPLE_RATE = 16_000


def load_audio(path: str | Path, sr: int = SAMPLE_RATE) -> np.ndarray:
    chunks: list[np.ndarray] = []
    with av.open(str(path)) as container:
        stream = container.streams.audio[0]
        resampler = av.AudioResampler(format="s16", layout="mono", rate=sr)
        for frame in container.decode(stream):
            for out in resampler.resample(frame):
                chunks.append(out.to_ndarray().reshape(-1))
        for out in resampler.resample(None):  # flush
            chunks.append(out.to_ndarray().reshape(-1))
    return np.concatenate(chunks).astype(np.float32) / 32768.0
