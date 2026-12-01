from lsa.vtt import parse_vtt

SAMPLE = """WEBVTT

00:00:00.790 --> 00:00:03.190
The following content is
provided under a Creative

00:00:03.190 --> 00:00:04.730
Commons license.

00:00:29.957 --> 00:00:30.790
ANA BELL: All right.

00:00:30.790 --> 00:00:33.100
Let's begin. [INAUDIBLE]
"""


def test_parse_drops_preamble_and_speaker_labels(tmp_path):
    p = tmp_path / "c.vtt"
    p.write_text(SAMPLE, encoding="utf-8")
    cues = parse_vtt(p)
    assert [c.text for c in cues] == ["All right.", "Let's begin. [INAUDIBLE]"]
    assert cues[0].start == 29.957 and cues[0].speaker_change
    assert cues[1].end == 33.1
