def test_device_can_be_forced(monkeypatch):
    from lsa.stt import device
    monkeypatch.setenv("LSA_DEVICE", "cpu")
    assert device() == ("cpu", "int8")
    monkeypatch.setenv("LSA_DEVICE", "cuda")
    assert device() == ("cuda", "float16")


def test_find_loops_needs_three_identical_segments_in_a_row():
    from lsa.stt import find_loops
    seg = lambda a, t: {"start": a, "end": a + 1, "text": t}
    segs = [seg(0, "수고하셨습니다."), seg(70, "수고하셨습니다."), seg(100, "수고하셨습니다."), seg(390, "정리합니다."),
            seg(400, "감사합니다."), seg(401, "감사합니다."), seg(402, "그러면")]
    assert find_loops(segs) == [(0.0, 390)]  # the two "감사합니다." in a row are not a loop
