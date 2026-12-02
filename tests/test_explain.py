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


def test_mark_unlisted_changes_catches_symbol_and_term_swaps():
    from lsa.explain import mark_unlisted_changes
    out, n = mark_unlisted_changes("The 2D Gaussian here, mu and sigma, are shown. The loss can be zero.",
                                   "the 2D Gaussian here, U and Sigma, are shown. both can be zero", {"loss", "sigma"})
    assert "{mu|원문: U}" in out and "{The loss|원문: both}" in out and n == 2
    same, n0 = mark_unlisted_changes("This allows us to sample from the density.", "this lets us sample from the density", {"loss"})
    assert n0 == 0 and same == "This allows us to sample from the density."


def test_mark_unfinished_wraps_a_completed_cut_sentence():
    from lsa.explain import mark_unfinished
    out, flag = mark_unfinished("C does not capture anything. If we constrain the code, the loss can be zero. [보충: x]",
                                "C doesn't capture anything and if we constrain the code so it only captures")
    assert flag and out.endswith("⟪If we constrain the code, the loss can be zero.⟫ [보충: x]")
    ok, flag2 = mark_unfinished("If we constrain the code so it only captures …", "if we constrain the code so it only captures")
    assert not flag2
