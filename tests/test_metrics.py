from lsa.metrics import error_type, normalize, score, score_terms, term_mistakes


def test_hangul_is_kept_and_error_types():
    assert normalize("그래서 칸볼루션 convolution 샘플 데이라") == "그래서 칸볼루션 convolution 샘플 데이라"
    assert error_type("칸볼루션") == "음차"
    assert error_type("discliminative") == "오인식"
    assert error_type("") == "누락"


def test_score_terms_counts_found_missed_and_overcorrection():
    gold = ["generative model", "discriminative", "discriminative"]
    hyp = "the generative model vs 디스크리미네이티브 and discriminative, also a GAN"
    s = score_terms(gold, hyp, {"GAN", "diffusion"})
    assert (s.spoken, s.found) == (3, 2)
    assert s.missed == {"discriminative": 1}
    assert s.added == {"gan": 1}  # on the slide but never said in this clip


def test_score_terms_longest_match_first():
    gold = ["encoder-decoder", "encoder"]
    hyp = "an encoder decoder structure, the encoder reduces"
    s = score_terms(gold, hyp, set())
    assert (s.spoken, s.found, s.extra) == (2, 2, 0)
    s2 = score_terms(gold, "an encoder decoder structure", set())
    assert s2.missed == {"encoder": 1}  # "encoder" inside "encoder decoder" is not a second hit


def test_normalize_identifiers_numbers_and_tags():
    assert normalize("It's mult_iter, isPalindrome(s) [INAUDIBLE]") == "its mult iter is palindrome s"
    assert normalize("costs 1,000 ops; pi = 3.14159.") == "costs 1000 ops pi 3.14159"


def test_term_error_rate_counts_only_terms():
    ref = "recursion uses a base case and memoization"
    hyp = "recursion uses the base case and memorization"
    s = score(ref, hyp, {"recursion", "memoization"})
    assert (s.term_errors, s.term_total) == (1, 2)
    assert s.nonterm_wer == 1 / 5  # "a" -> "the"
    assert term_mistakes(ref, hyp, {"recursion", "memoization"}) == [("memoization", "memorization")]
