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


def test_symbol_swap_marked_even_if_symbol_appears_elsewhere():
    from lsa.explain import mark_unlisted_changes
    out, n = mark_unlisted_changes("The Z is varying more. It is widely spread, the Z, compared to X.",
                                   "the Z is varying more. it is widely spread, the C, compared to X.")
    assert "{Z,|원문: C}" in out or "{Z|원문: C}" in out
    assert n == 1


def test_heard_label_prefers_closest_spelled_raw_word():
    from lsa.explain import mark_unlisted_changes
    out, _ = mark_unlisted_changes("what is the maximum likelihood density function?",
                                   "what is the evaluation maximally likelihood density function?", {"maximum"})
    assert "원문: evaluation" not in out


def test_unfinished_not_marked_when_text_repeats_the_transcript_end():
    from lsa.explain import mark_unfinished
    out, flag = mark_unfinished("So we put Q first. Because in this way the formula is Q times log Q over P or",
                                "so we put Q first because in this way the formula is Q times log Q over P or")
    assert not flag and "⟪" not in out


def test_second_decision_does_not_nest_inside_the_first():
    from lsa.explain import render_decisions
    out, _ = render_decisions("zero mean and unit variance",
                              [{"heard": "variation", "decided": "variance"}, {"heard": "V", "decided": "variance"}],
                              "zero V and unit variation")
    assert out == "zero mean and unit {variance|원문: variation}"


def test_function_word_swaps_are_not_symbol_changes():
    from lsa.explain import mark_unlisted_changes
    out, n = mark_unlisted_changes("Estimating the density from a set of samples. The question is how to obtain F.",
                                   "estimating the density from the set of samples. X how to obtain F is the question", {"density"})
    assert "{a|" not in out and "원문: X}" not in out


def test_symbol_to_term_or_greek_is_marked():
    from lsa.explain import mark_unlisted_changes
    out, n = mark_unlisted_changes("with zero mean and unit variance, mu and sigma", "with zero V and unit variance, U and sigma", {"mean"})
    assert "{mean|원문: V}" in out and "{mu|원문: U}" in out


def test_render_decisions_plural_skip_and_closest_heard():
    from lsa.explain import render_decisions
    out, _ = render_decisions("the function value will be the maximum for some model choices with unit variance",
                              [{"heard": "evaluation", "decided": "maximum"}, {"heard": "models", "decided": "model"},
                               {"heard": "V", "decided": "variance"}, {"heard": "variation", "decided": "variance"}],
                              "the function value evaluation will be the maximum with some of the models choices with unit variation V")
    assert "{model|" not in out  # singular/plural only
    assert "{maximum|원문: evaluation}" in out  # kept on purpose: indistinguishable from a real dropped term
    assert "{variance|원문: variation}" in out


def test_reworded_plural_not_marked_after_relabel():
    from lsa.explain import mark_unlisted_changes
    out, n = mark_unlisted_changes("But if we have some model choices, we can select",
                                   "But if we have this, some of the choices of the models we can select", {"model"})
    assert n == 0 and "{" not in out
