from lsa.correct import apply_edits, guard

TEXT = "so the uh 칸볼루션 layer uses a big learning model, our uh our search"


def test_guard_accepts_term_fixes():
    assert guard("칸볼루션", "convolution", TEXT) == ""
    assert guard("big learning", "deep learning", TEXT) == ""


def test_guard_refuses_style_edits_and_inventions():
    assert guard("our uh our search", "our search", TEXT) == "only deletes words"
    assert guard("the uh 칸볼루션", "the 칸볼루션", TEXT) == "only fillers/punctuation changed"
    assert guard("residual network", "ResNet", TEXT) == "original not found in transcript"
    assert guard("layer", "layer of a very deep residual network trained on data", TEXT) == "adds too many words"


def test_guard_refuses_unrelated_rewrites():
    text = "affine uh alignment parameters and discliminative model with branch vector"
    assert guard("affine uh alignment parameters", "affine registration", text) == "does not sound like the original"
    assert guard("discliminative", "discriminative", text) == ""
    assert guard("branch vector", "branch factor", text) == ""


def test_guard_requires_slide_evidence_when_slides_are_used():
    slides = "[slide 3] Convolution layers\nA convolution layer applies filters"
    assert guard("칸볼루션", "convolution", TEXT, evidence=slides) == ""
    assert guard("big learning", "deep learning", TEXT, evidence=slides) == "not on the slides: deep"


def test_apply_edits_keeps_record_of_refusals():
    out, edits = apply_edits(TEXT, [{"original": "칸볼루션", "corrected": "convolution", "reason": "term"},
                                    {"original": "our uh our", "corrected": "our", "reason": "filler"}])
    assert out == "so the uh convolution layer uses a big learning model, our uh our search"
    assert [e.applied for e in edits] == [True, False]
