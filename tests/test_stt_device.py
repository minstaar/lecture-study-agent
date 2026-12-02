def test_device_can_be_forced(monkeypatch):
    from lsa.stt import device
    monkeypatch.setenv("LSA_DEVICE", "cpu")
    assert device() == ("cpu", "int8")
    monkeypatch.setenv("LSA_DEVICE", "cuda")
    assert device() == ("cuda", "float16")
