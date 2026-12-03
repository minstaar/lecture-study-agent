import asyncio


def test_server_exposes_the_study_tools():
    from lsa.mcp_server import server

    tools = asyncio.run(server.list_tools())
    names = {t.name for t in tools}
    assert {"open_lecture", "list_sections", "get_section", "listen_again", "search_slides",
            "save_explanation", "revise_sentence", "set_section_slide", "export_notes"} <= names
    save = next(t for t in tools if t.name == "save_explanation")
    assert "sentences" in str(save.inputSchema if hasattr(save, "inputSchema") else save.input_schema)


def test_set_section_slide_splits_and_records(tmp_path, monkeypatch):
    import json
    from lsa.lecture import Lecture
    from lsa.slides import Slide

    seg = lambda t0, txt: {"start": t0, "end": t0 + 5, "text": txt,
                           "words": [{"word": " " + txt, "start": t0, "end": t0 + 5, "prob": 0.9}]}
    (tmp_path / "transcript.json").write_text(json.dumps({"model": "x", "language": "ko", "segments": [
        seg(0, "알람"), seg(10, "지진"), seg(20, "강도")]}), encoding="utf-8")
    (tmp_path / "lecture.json").write_text(json.dumps({"audio": "a.m4a", "slides": [], "duration": 25, "sections": [
        {"id": 1, "slide": 1, "start": 0, "end": 25, "title": "A"}]}), encoding="utf-8")
    monkeypatch.setattr("lsa.lecture._deck", lambda pdfs: [Slide(1, "A", "A"), Slide(2, "B", "B")])
    lec = Lecture(str(tmp_path))
    out = lec.set_section_slide(1, 2, "talks about B from 10 s", from_time=10)
    secs = lec.sections()
    assert [(s["id"], s["slide"], s["start"], s["end"]) for s in secs] == [(1, 1, 0, 10.0), (2, 2, 10.0, 25)]
    assert out["change"]["from"] == 1 and out["change"]["split_from"] == 1
    assert json.loads((tmp_path / "lecture.json").read_text(encoding="utf-8"))["slide_changes"][0]["to"] == 2


def test_split_part_keeps_the_automatic_slide(tmp_path, monkeypatch):
    import json
    from lsa.lecture import Lecture
    from lsa.slides import Slide

    seg = lambda t0, txt: {"start": t0, "end": t0 + 5, "text": txt,
                           "words": [{"word": " " + txt, "start": t0, "end": t0 + 5, "prob": 0.9}]}
    (tmp_path / "transcript.json").write_text(json.dumps({"model": "x", "language": "ko", "segments": [
        seg(0, "알람"), seg(10, "지진")]}), encoding="utf-8")
    (tmp_path / "lecture.json").write_text(json.dumps({"audio": "a.m4a", "slides": [], "duration": 15, "sections": [
        {"id": 1, "slide": 3, "start": 0, "end": 15, "title": "C"}]}), encoding="utf-8")
    monkeypatch.setattr("lsa.lecture._deck", lambda pdfs: [Slide(k, t, t) for k, t in ((1, "A"), (2, "B"), (3, "C"))])
    lec = Lecture(str(tmp_path))
    lec.set_section_slide(1, 2, "first fix")
    out = lec.set_section_slide(1, 1, "talk moves on", from_time=10)
    assert out["change"]["auto_slide"] == 3 and out["change"]["from"] == 2
    lec.explanations = {}
    md = lec.export().read_text(encoding="utf-8")
    assert "슬라이드 정렬 수정 기록" in md and "first fix" in md


def test_tool_calls_are_traced(tmp_path, monkeypatch):
    import json
    from lsa import mcp_server
    from lsa.lecture import Lecture
    from lsa.slides import Slide

    (tmp_path / "transcript.json").write_text(json.dumps({"model": "x", "language": "en", "segments": [
        {"start": 0, "end": 5, "text": "hello", "words": [{"word": " hello", "start": 0, "end": 5, "prob": 0.9}]}]}),
        encoding="utf-8")
    (tmp_path / "lecture.json").write_text(json.dumps({"audio": "a.m4a", "slides": [], "duration": 5, "sections": [
        {"id": 1, "slide": 1, "start": 0, "end": 5, "title": "A"}]}), encoding="utf-8")
    monkeypatch.setattr("lsa.lecture._deck", lambda pdfs: [Slide(1, "A", "A"), Slide(2, "B", "B")])
    monkeypatch.setitem(mcp_server._state, "lecture", Lecture(str(tmp_path)))
    mcp_server.list_sections()
    mcp_server.set_section_slide(section_id=1, slide=2, reason="talks about B")
    recs = [json.loads(l) for l in (tmp_path / "trace.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [r["tool"] for r in recs] == ["list_sections", "set_section_slide"]
    assert recs[1]["args"]["reason"] == "talks about B" and "result" in recs[1]


def test_split_part_that_keeps_its_slide_is_not_headed_as_a_correction(tmp_path, monkeypatch):
    import json
    from lsa.lecture import Lecture
    from lsa.slides import Slide

    seg = lambda t0, txt: {"start": t0, "end": t0 + 5, "text": txt,
                           "words": [{"word": " " + txt, "start": t0, "end": t0 + 5, "prob": 0.9}]}
    (tmp_path / "transcript.json").write_text(json.dumps({"model": "x", "language": "en", "segments": [
        seg(0, "topics here"), seg(10, "computer does")]}), encoding="utf-8")
    (tmp_path / "lecture.json").write_text(json.dumps({"audio": "a.m4a", "slides": [], "duration": 15, "sections": [
        {"id": 1, "slide": 2, "start": 0, "end": 15, "title": "B"}]}), encoding="utf-8")
    monkeypatch.setattr("lsa.lecture._deck", lambda pdfs: [Slide(1, "A", "A"), Slide(2, "B", "B")])
    lec = Lecture(str(tmp_path))
    lec.set_section_slide(1, 2, "B starts at 10 s", from_time=10)   # later part keeps slide 2
    lec.set_section_slide(1, 1, "first part is about A")
    for sid in (1, 2):
        lec.save_explanation(sid, [{"text": "x", "source": "", "start": 0, "end": 1}], [], [])
    md = lec.export().read_text(encoding="utf-8")
    heads = [l for l in md.splitlines() if l.startswith("## [")]
    assert "자동 정렬은 2, 이유: first part is about A" in heads[0]
    assert "정렬 수정" not in heads[1]
