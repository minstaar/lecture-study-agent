from lsa.clova import parse_clova, text_between

SAMPLE = """강의 11/19
2026.11.19 목 오후 12:03 ・ 72분 8초
홍길동


참석자 1 00:00
Once in a while 그 그럴 수도 있어요.
그래서 then we generate some 샘플

참석자 1 00:19
probability density function

참석자 2 1:02:05
마지막 질문


clovanote.naver.com
"""


def test_parse_clova(tmp_path):
    p = tmp_path / "t.txt"
    p.write_text(SAMPLE, encoding="utf-8")
    cues = parse_clova(p, total_seconds=3730)
    assert [(c.start, c.end) for c in cues] == [(0.0, 19.0), (19.0, 3725.0), (3725.0, 3730)]
    assert cues[0].text == "Once in a while 그 그럴 수도 있어요. 그래서 then we generate some 샘플"
    assert "홍길동" not in " ".join(c.text for c in cues)  # owner name in the header is dropped
    assert text_between(cues, 10, 20) == cues[0].text + " " + cues[1].text
