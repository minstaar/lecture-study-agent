import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("device,expected", [(("cpu", "int8"), "large-v3-turbo"), (("cuda", "float16"), "large-v3")])
def test_picker_uses_available_device_and_a_new_workdir(tmp_path, monkeypatch, device, expected):
    from lsa import cli, stt

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["lsa", "prepare", "--pick-files"])
    monkeypatch.setattr(cli, "pick_lecture_files", lambda: ("lecture.m4a", ["01.pdf", "02.pdf"], "ko"))
    monkeypatch.setattr(stt, "device", lambda: device)
    prepared = []

    def prepare(audio, slides, workdir, model, language):
        prepared.append(Path(workdir))
        assert audio == "lecture.m4a" and slides == ["01.pdf", "02.pdf"]
        assert model == expected and language == "ko"
        assert Path(workdir).parent == Path("data/private")
        assert Path(workdir).is_dir()
        return {"duration": 60, "sections": []}

    monkeypatch.setattr(cli, "prepare", prepare)
    cli.main()
    cli.main()
    assert len(set(prepared)) == 2


def test_manual_prepare_keeps_existing_defaults(monkeypatch):
    from lsa import cli, stt

    monkeypatch.setattr(sys, "argv", ["lsa", "prepare", "--audio", "a.wav", "--slides", "a.pdf", "--workdir", "out"])
    monkeypatch.setattr(stt, "device", lambda: ("cpu", "int8"))

    def prepare(audio, slides, workdir, model, language):
        assert (audio, slides, workdir, model, language) == ("a.wav", ["a.pdf"], "out", "large-v3", "en")
        return {"duration": 60, "sections": []}

    monkeypatch.setattr(cli, "prepare", prepare)
    cli.main()


def test_cancelling_picker_creates_no_workdir(tmp_path, monkeypatch):
    from lsa import cli

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["lsa", "prepare", "--pick-files"])
    monkeypatch.setattr(cli, "pick_lecture_files", lambda: None)

    cli.main()
    assert not Path("data").exists()
