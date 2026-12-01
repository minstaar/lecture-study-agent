from lsa.slides import learn_glyph_map, repair_text, repair_word


def test_repairs_broken_ligatures():
    assert repair_word("notaAon")[0] == "notation"
    assert repair_word("dicSonaries")[0] == "dictionaries"
    assert repair_word("geGng")[0] == "getting"  # G = "tti"
    assert repair_word("Ayer")[0] == "After"  # lowercase y = "ft"
    assert repair_word("oien")[0] == "often"


def test_leaves_identifiers_and_real_words_alone():
    for w in ["mult", "fib", "isPalindrome", "def", "print", "recursion", "O(n)", "1st", "2nd", "64GB"]:
        assert repair_word(w)[0] == w


def test_deck_glyph_map_resolves_ambiguous_words():
    deck = ["func!on and opera!ons", "implementa!ons take !me", "a !ght bound"]
    glyphs = learn_glyph_map(deck)
    assert glyphs == {"!": "ti"}
    assert repair_text("a !ght bound", glyphs) == "a tight bound"
    assert repair_text("run !me", glyphs) == "run time"  # "!me" is not "me"
    assert repair_text("Mul!plica!on", glyphs) == "Multiplication"  # repeated glyph
    assert repair_text("prod *= i!", glyphs) == "prod *= i!"  # trailing "!" is punctuation


def test_glyph_initial_capital():
    glyphs = {"S": "ti", "0": "ti"}
    assert repair_word("Smes", glyphs)[0] == "times"
    for w in ["isSubset", "printMove", "minTimes", "KeyError"]:
        assert repair_word(w, glyphs)[0] == w
