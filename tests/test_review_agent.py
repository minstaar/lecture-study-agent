from lsa.review_agent import Word, detect_spans, fix_guard


def test_fix_guard_needs_audio_or_sound_alike_slide_spelling():
    slides = "[slide 3] Generative Models\np(x) density, variational autoencoder"
    # slide title swapped in for an unrelated word: refused (seen on the dev part of the lecture)
    assert fix_guard("POX", "Generative Models", ["what can we do with p of x"], slides) != ""
    # audio supports it
    assert fix_guard("POX", "p of x", ["so the p of x here"], slides) == ""
    # sound-alike spelling fix supported by the slide
    assert fix_guard("variation", "variational", [], slides) == ""
    # seen in development: neighbouring words in the re-listen must not justify a swap
    assert fix_guard("the", "baseboard", ["this is the baseboard"], slides) != ""
    # slide spelling cannot add a word that was not heard
    assert fix_guard("generative", "generative models", [], slides + " models") != ""
    # Hangul transliteration needs audio evidence
    assert fix_guard("오토 인코더", "autoencoder", [], slides + " autoencoder") != ""


def test_detect_spans_notation_slot():
    words = [Word(i, i, i + 0.5, t, 0.95) for i, t in enumerate("and P data X given Z is the decoder".split())]
    spans = detect_spans(words, {"decoder"})
    assert any("notation slot" in r for s in spans for r in s.reasons)
