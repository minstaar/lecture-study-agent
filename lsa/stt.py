"""Speech-to-text with faster-whisper, optionally hinted with slide terms.

The slide deck tells us which domain words the lecturer is likely to say
("memoization", "isPalindrome", "Fibonacci"). Whisper accepts a list of
`hotwords` that biases decoding towards them in every 30 s window.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, asdict, field
from pathlib import Path

import numpy as np


def _add_cuda_dlls() -> None:
    """Make pip-installed CUDA 12 libraries (cuBLAS, cuDNN) visible on Windows."""
    if sys.platform != "win32":
        return
    base = Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"
    for sub in ("cublas", "cudnn", "cuda_nvrtc"):
        d = base / sub / "bin"
        if d.is_dir():
            os.add_dll_directory(str(d))
            os.environ["PATH"] = str(d) + os.pathsep + os.environ.get("PATH", "")


_add_cuda_dlls()


@dataclass
class Word:
    start: float
    end: float
    word: str
    prob: float


@dataclass
class Segment:
    start: float
    end: float
    text: str
    avg_logprob: float
    no_speech_prob: float
    words: list[Word] = field(default_factory=list)


_MODELS: dict = {}


def device() -> tuple[str, str]:
    """(device, compute type): an NVIDIA GPU if CTranslate2 sees one, otherwise the CPU with int8 weights.
    Override with LSA_DEVICE=cpu or LSA_DEVICE=cuda."""
    forced = os.environ.get("LSA_DEVICE", "").lower()
    if forced in ("cpu", "cuda"):
        return (forced, "float16" if forced == "cuda" else "int8")
    try:
        import ctranslate2

        if ctranslate2.get_cuda_device_count() > 0:
            return ("cuda", "float16")
    except Exception:
        pass
    return ("cpu", "int8")


def get_model(name: str):
    from faster_whisper import WhisperModel

    if name not in _MODELS:
        dev, ctype = device()
        _MODELS[name] = WhisperModel(name, device=dev, compute_type=ctype)
    return _MODELS[name]


def transcribe(audio: np.ndarray, model: str = "large-v3", hotwords: list[str] | None = None,
               initial_prompt: str | None = None, offset: float = 0.0, language: str | None = "en") -> list[Segment]:
    """language: "en", "ko", ... or None to let Whisper detect it. Forcing the wrong language makes Whisper
    translate instead of transcribe (D2: forcing "ko" on an English lecture produced Korean translations)."""
    m = get_model(model)
    segments, _ = m.transcribe(
        audio,
        language=language,
        beam_size=5,
        vad_filter=True,
        word_timestamps=True,
        condition_on_previous_text=True,
        hotwords=" ".join(hotwords) if hotwords else None,
        initial_prompt=initial_prompt,
    )
    out = []
    for s in segments:
        words = [Word(round(w.start + offset, 2), round(w.end + offset, 2), w.word, round(w.probability, 3))
                 for w in (s.words or [])]
        out.append(Segment(round(s.start + offset, 2), round(s.end + offset, 2), s.text.strip(),
                           round(s.avg_logprob, 3), round(s.no_speech_prob, 3), words))
    return out


def to_json(segs: list[Segment]) -> list[dict]:
    return [asdict(s) for s in segs]


def from_json(data: list[dict]) -> list[Segment]:
    return [Segment(**{**d, "words": [Word(**w) for w in d["words"]]}) for d in data]
