from lsa.explain import mark_unsupported, pieces
from lsa.review_agent import Word


def test_mark_unsupported_wraps_runs_of_new_content_words():
    out, n = mark_unsupported("Images have 256x256x3 = 196608 dimensions, so the model concentrates probability mass.",
                              "images are high dimensional and the model puts probability on a small part")
    assert "⟪256x256x3⟫" in out and "⟪196608⟫" in out and n >= 3
    assert "the model" in out and "probability" in out  # supported words stay plain


def test_pieces_cut_near_20_seconds_on_sentence_ends():
    words = [Word(i, i * 2.0, i * 2.0 + 1.5, "word." if i % 12 == 11 else "word", 0.9) for i in range(40)]
    ps = pieces(words)
    assert all(p[-1].end - p[0].start < 40 for p in ps) and sum(len(p) for p in ps) == 40
