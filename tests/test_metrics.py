from lsa.metrics import normalize, score, term_mistakes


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
