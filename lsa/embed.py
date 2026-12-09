"""Multilingual sentence embeddings for aligning speech and slides written in different languages.

A Korean lecture on English slides shares almost no words with them: in the Korean lecture only 232 of
1,986 nouns, Latin words and numbers in the transcript occur on the slides, mostly digits and single
letters, because English terms are transcribed in Hangul ("로컬 스메틱" for local semantics). Word
matching cannot align that. An embedding model trained on many languages compares meaning instead.

Runs locally (GPU if available). Model: BAAI/bge-m3 by default, LSA_EMBED_MODEL to change it.
"""

from __future__ import annotations

import os

import numpy as np

DEFAULT_MODEL = "BAAI/bge-m3"
_MODELS: dict = {}


def model_name() -> str:
    return os.environ.get("LSA_EMBED_MODEL", DEFAULT_MODEL)


def encode(texts: list[str], name: str | None = None) -> np.ndarray:
    """Unit-length embeddings, one row per text."""
    import torch
    from sentence_transformers import SentenceTransformer

    name = name or model_name()
    if name not in _MODELS:
        from lsa.stt import device

        embed_device = "cuda" if device()[0] == "cuda" and torch.cuda.is_available() else "cpu"
        _MODELS[name] = SentenceTransformer(name, device=embed_device)
    return _MODELS[name].encode(texts, batch_size=16, normalize_embeddings=True, show_progress_bar=False)
