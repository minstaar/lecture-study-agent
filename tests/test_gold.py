import pytest

from lsa.gold import resolve, slide_at
from lsa.vtt import Cue

CUES = [
    Cue(0.0, 10.0, "All right. Let's begin."),
    Cue(10.0, 20.0, "Today we're going to talk about recursion."),
    Cue(20.0, 30.0, "Let me back up for a second. Here is the old slide."),
    Cue(30.0, 40.0, "OK, back to recursion."),
]


def test_resolve_phrases_to_times_and_allows_revisits():
    labels = {"segments": [
        {"slides": [1], "starts_with": "all right, let's BEGIN"},  # case/punctuation-insensitive
        {"slides": [2], "starts_with": "Today we're going"},
        {"slides": [1], "starts_with": "Let me back up"},
        {"slides": [2], "starts_with": "OK, back to recursion."},
    ]}
    segs = resolve(labels, CUES)
    assert [(s.slides, s.start, s.end) for s in segs] == [
        ([1], 0.0, 10.0), ([2], 10.0, 20.0), ([1], 20.0, 30.0), ([2], 30.0, 40.0)]
    assert slide_at(segs, 25.0) == [1]


def test_phrase_mid_cue_is_interpolated():
    segs = resolve({"segments": [{"slides": [1], "starts_with": "All right"},
                                 {"slides": [2], "starts_with": "Here is the old slide"}]}, CUES)
    assert 24.0 < segs[1].start < 30.0


def test_missing_phrase_raises():
    with pytest.raises(ValueError):
        resolve({"segments": [{"slides": [1], "starts_with": "never said"}]}, CUES)
