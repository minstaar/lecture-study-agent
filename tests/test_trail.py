from lsa.trail import check_sentence, completes_cut_sentence, diff_changes, render, unsupported_words


def test_diff_records_every_change_without_word_lists():
    ch = diff_changes("the 2D Gaussian here, U and Sigma, are shown", "The 2D Gaussian here, mu and sigma, are shown.")
    assert ch == [{"op": "replace", "raw": "U", "new": "mu"}]


def test_unsupported_words_are_content_words_missing_from_source():
    bad = unsupported_words("Images have 196608 dimensions, so the model concentrates mass.",
                            "images are high dimensional and the model puts mass on a small part")
    assert "196608" in bad and "concentrates" in bad and "model" not in bad


def test_completed_cut_sentence():
    assert completes_cut_sentence("If we constrain the code, the loss can be zero.", "if we constrain the code so it only captures")
    assert not completes_cut_sentence("If we constrain the code so it only captures…", "if we constrain the code so it only captures")
    assert not completes_cut_sentence("The loss is minimized.", "the loss is minimized.")


def test_decisions_need_their_heard_text_in_the_transcript():
    tr = check_sentence("the decoder G of theta", "decoder G data", decisions=[
        {"heard": "data", "decided": "theta"}, {"heard": "phi", "decided": "theta"}])
    assert [d["heard"] for d in tr["decisions"]] == ["data"]
    assert len(tr["rejected_decisions"]) == 1
    md = render("the decoder G of theta", tr, ["θ is the decoder's parameters"])
    assert "{theta|원문: data}" in md and "[보충: θ is the decoder's parameters]" in md


def test_numbers_split_and_spoken_number_words_support_digits():
    assert unsupported_words("a 100×100 image with 0 mean", "a hundred by hundred image with zero mean") == []
    assert unsupported_words("trained on 1000000 images", "trained on many images") == ["1000000"]


def test_section_level_checks():
    from lsa.trail import check_section
    raw = "the decoder G data maps z to x and the encoder Q P maps x to z and so"
    tr = check_section(["The decoder G_theta maps z to x.", "The theta here is the decoder's parameter.",
                        "The encoder Q_phi maps x to z, and so"], raw,
                       decisions=[{"heard": "data", "decided": "theta"}, {"heard": "P", "decided": "phi"}])
    assert tr["rejected_decisions"] == []  # "theta" in sentence 2 does not need "data" in sentence 2's own time range
    assert not any(s["completes_cut_sentence"] for s in tr["sentences"][:-1])  # only the last sentence is checked
    assert not tr["sentences"][-1]["completes_cut_sentence"]  # ends like the transcript


def test_heard_must_be_whole_words():
    from lsa.trail import heard_in
    assert heard_in("Q P", "the encoder Q P maps x")
    assert not heard_in("P", "the decoder maps x to a sample")  # the letter p inside words does not count
