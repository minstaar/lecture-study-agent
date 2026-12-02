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
               initial_prompt: str | None = None, offset: float = 0.0, language: str | None = "en",
               condition_on_previous_text: bool = True) -> list[Segment]:
    """language: "en", "ko", ... or None to let Whisper detect it. Forcing the wrong language makes Whisper
    translate instead of transcribe (D2: forcing "ko" on an English lecture produced Korean translations)."""
    m = get_model(model)
    segments, _ = m.transcribe(
        audio,
        language=language,
        beam_size=5,
        vad_filter=True,
        word_timestamps=True,
        condition_on_previous_text=condition_on_previous_text,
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


LOOP_MIN = 3  # consecutive identical segments that count as a repetition loop


def find_loops(segs: list, min_repeats: int = LOOP_MIN) -> list[tuple[float, float]]:
    """Spans where Whisper repeated the same segment text min_repeats+ times in a row, with nothing else between.

    Feeding the previous text to the decoder (condition_on_previous_text) can lock Whisper into a loop: on a
    Korean lecture it wrote "수고하셨습니다." 11 times over 6.5 minutes of real lecture speech. The span runs from
    the end of the segment before the loop to the start of the one after it, the stretch the loop covered."""
    text = lambda s: (s["text"] if isinstance(s, dict) else s.text).strip()
    start = lambda s: s["start"] if isinstance(s, dict) else s.start
    end = lambda s: s["end"] if isinstance(s, dict) else s.end
    spans, i = [], 0
    while i < len(segs):
        j = i
        while j + 1 < len(segs) and text(segs[j + 1]) == text(segs[i]):
            j += 1
        if j - i + 1 >= min_repeats and text(segs[i]):
            lo = end(segs[i - 1]) if i > 0 else 0.0
            hi = start(segs[j + 1]) if j + 1 < len(segs) else end(segs[j])
            spans.append((lo, hi))
        i = j + 1
    return spans


def repair_loops(audio: np.ndarray, segs: list[Segment], model: str = "large-v3", language: str | None = "en",
                 sample_rate: int = 16000) -> tuple[list[Segment], list[dict]]:
    """Re-transcribe only the repetition loops without previous-text conditioning (a fresh decode, as the re-listen
    tool does) and splice the result in. Conditioning stays on elsewhere: it found more terms on the real English
    lecture (84.2% vs 79.9% without it). Returns the segments and a record of each repair."""
    repairs = []
    for lo, hi in find_loops(segs):
        part = audio[int(lo * sample_rate):int(hi * sample_rate)]
        new = transcribe(part, model=model, language=language, offset=lo, condition_on_previous_text=False)
        old = [s for s in segs if lo <= s.start < hi]
        repairs.append({"start": round(lo, 2), "end": round(hi, 2), "loop_text": old[0].text if old else "",
                        "segments_before": len(old), "segments_after": len(new),
                        "words_after": sum(len(s.words) for s in new)})
        segs = sorted([s for s in segs if not lo <= s.start < hi] + new, key=lambda s: s.start)
    return segs, repairs


def to_json(segs: list[Segment]) -> list[dict]:
    return [asdict(s) for s in segs]


def from_json(data: list[dict]) -> list[Segment]:
    return [Segment(**{**d, "words": [Word(**w) for w in d["words"]]}) for d in data]
