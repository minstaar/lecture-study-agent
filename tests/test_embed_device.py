import sys
from types import SimpleNamespace


def test_cpu_only_torch_uses_cpu_even_when_whisper_can_use_cuda(monkeypatch):
    from lsa import embed, stt

    monkeypatch.setattr(stt, "device", lambda: ("cuda", "float16"))
    monkeypatch.setattr(embed, "_MODELS", {})
    monkeypatch.setitem(sys.modules, "torch", SimpleNamespace(cuda=SimpleNamespace(is_available=lambda: False)))

    def load_model(name, device):
        assert device == "cpu"
        return SimpleNamespace(encode=lambda texts, **kwargs: texts)

    monkeypatch.setitem(sys.modules, "sentence_transformers", SimpleNamespace(SentenceTransformer=load_model))
    assert embed.encode(["lecture"]) == ["lecture"]
