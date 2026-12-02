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


def test_source_quote_must_be_in_the_transcript():
    from lsa.trail import source_found
    raw = "[06:02|362.6s] ⟨POX.⟩ POX is density of the sample X. And if we have the POX,"
    assert source_found("POX is the density of the sample X", raw)  # small differences are fine
    assert not source_found("the model maximises the likelihood of the data", raw)
    assert not source_found("X", raw)  # too short to say where it comes from


def test_korean_nouns_are_checked_through_particles():
    raw = "그래서 이 에이전트가 보상을 최대화하는 정책을 찾는 거죠"
    assert unsupported_words("에이전트는 보상을 최대화하는 정책을 찾는다.", raw, language="ko") == []
    assert unsupported_words("에이전트는 가치함수를 학습한다.", raw, language="ko") == ["가치", "함수", "학습"]
    # an English lecture explained in Korean: Korean words are not compared with the English transcript
    assert unsupported_words("에이전트는 정책을 찾는다.", "the agent finds a policy", language="en") == []


def test_korean_decisions_and_marks():
    from lsa.trail import check_section, heard_in
    assert heard_in("큐러닝", "오늘은 큐러닝을 배웁니다")
    tr = check_section(["오늘은 Q-learning을 배운다."], "오늘은 큐러닝을 배웁니다.",
                       decisions=[{"heard": "큐러닝", "decided": "Q-learning"}], language="ko")
    assert tr["rejected_decisions"] == [] and tr["sentences"][0]["unsupported"] == []
    md = render("모델은 정책을 찾는다.", {"decisions": [], "unsupported": ["모델"], "completes_cut_sentence": False})
    assert md.startswith("⟪모델⟫은")


def test_decision_labels_drop_copied_marks():
    from lsa.trail import check_section
    tr = check_section(["mu and sigma"], "⟨U⟩ and ⟨Sigma,⟩ are shown", decisions=[{"heard": "⟨U⟩", "decided": "mu."}])
    assert tr["decisions"][0]["heard"] == "U" and tr["decisions"][0]["decided"] == "mu"


def test_korean_nouns_supported_by_characters_and_declared_decisions():
    # the analyser splits transliterations differently in different sentences, and "각각" is an adverb in the transcript
    raw = "베이지룸은 많이 쓰니까 각각 CPT에 붙어 있다"
    assert unsupported_words("베이즈 정리를 많이 쓴다.", raw, allowed={"베이즈", "정리를"}, language="ko") == []
    assert unsupported_words("각각에 CPT가 붙어 있다.", raw, language="ko") == []
    assert unsupported_words("역수를 취한다.", raw, language="ko") == ["역수"]


def test_source_status_tells_short_from_missing():
    from lsa.trail import source_status
    raw = "베이지룸은 많이 쓰니까 우리가"
    assert source_status("많이 쓰니까", raw) == "found"  # short quotes must match exactly, and do
    assert source_status("쓰니", raw) == "too short"
    assert source_status("", raw) == "missing"
    assert source_status("적게 쓰니까", raw) == "not found"


def test_decision_mark_goes_to_its_own_sentence():
    from lsa.trail import check_section
    raw = "알람이 울리면 이웃이 나한테 연락이 와요"
    tr = check_section(["알람이 울린다.", "이웃이 알람이 울렸다고 전화한다."], raw,
                       decisions=[{"heard": "연락이", "decided": "알람이"}],
                       sources=["알람이 울리면", "이웃이 나한테 연락이 와요"], language="ko")
    assert tr["decisions"][0]["sentence"] == 2  # not sentence 1, whose transcript already says 알람이
