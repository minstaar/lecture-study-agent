"""Trail for an explanation written from a transcript: what changed, and what has no source.

Everything here is a general principle, not a patch for a particular sentence. Earlier versions
(lsa/explain.py, kept for the experiment record) grew word lists and special cases tuned on the
evaluation clips (Greek letter names, a math vocabulary, "a"/"I" are not symbols, ...). They are
not used here.

  changes      every word-level difference between the transcript and the explanation (difflib)
  unsupported  content words and numbers found in neither the transcript nor the re-listen
  decisions    terms the writer says it decided from context; kept only if what it "heard" is in the transcript
  completed    the transcript stops mid-sentence but the explanation finishes the sentence
  source       each sentence quotes the stretch of transcript it explains; the quote must be found there.
               This is the one check that works whatever the languages are (a Korean explanation of an
               English lecture shares no words with it, so its content words cannot be compared)

Languages: Latin words and numbers are checked against English word frequencies, as before. When the
lecture is Korean, Korean nouns (kiwipiepy morphemes, so attached particles do not matter) are checked too.
"""

from __future__ import annotations

import difflib
import re

from lsa.lang import has_hangul, is_korean, ko_units


def norm_tok(w: str) -> str:
    return re.sub(r"[^a-z0-9가-힣]", "", w.lower())


def _stem(w: str) -> str:
    return re.sub(r"(ations?|ings?|ies|es|s|ed|al|ly)$", "", w)


def diff_changes(raw: str, text: str) -> list[dict]:
    """All word-level differences: {"op": replace|insert|delete, "raw": ..., "new": ...}."""
    rw, tw = raw.split(), text.split()
    sm = difflib.SequenceMatcher(a=[norm_tok(x) for x in rw], b=[norm_tok(x) for x in tw], autojunk=False)
    out = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            continue
        old, new = " ".join(rw[a0:a1]), " ".join(tw[b0:b1])
        if norm_tok(old) == norm_tok(new):
            continue  # punctuation or case only
        out.append({"op": op, "raw": old, "new": new})
    return out


_NUMBER_WORDS = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
                 "seven": "7", "eight": "8", "nine": "9", "ten": "10", "hundred": "100", "thousand": "1000",
                 "million": "1000000"}


def _units(s: str) -> list[str]:
    """Words and numbers as separate units: "100×100" -> 100, 100; "p(x|z)" -> p, x, z."""
    return re.findall(r"[a-z]+|\d+", s.lower())


def _support_set(text: str) -> set[str]:
    out = set()
    for u in _units(text):
        out.add(_stem(u))
        if u in _NUMBER_WORDS:
            out.add(_NUMBER_WORDS[u])  # spoken "zero" supports a written 0
    return out


def unsupported_words(text: str, support: str, allowed: set[str] = frozenset(), language: str | None = None) -> list[str]:
    """Content words and numbers in the text that occur in neither the support text nor `allowed`.
    "Content word" = a number, or a word uncommon enough not to be grammar (word frequency < 5.0).
    Text is split into words and numbers first, so "100×100" is checked as 100 and 100, and a spoken
    number word ("zero", "hundred") supports the digits."""
    from wordfreq import zipf_frequency

    ok = _support_set(support) | _support_set(" ".join(allowed))
    out = []
    for u in _units(text):
        content = u.isdigit() or (len(u) > 2 and zipf_frequency(u, "en") < 5.0)
        if content and _stem(u) not in ok and u not in out:
            out.append(u)
    if is_korean(language) and has_hangul(text):
        # No Korean word-frequency list here (wordfreq needs MeCab for Korean), so every Korean noun of two or
        # more syllables counts as content; one-syllable nouns (것, 수, 값) are mostly grammar or too short to judge.
        # A noun is supported if it is a noun of the support, or occurs in it as characters at all: the analyser
        # splits the same transliterated word differently in different sentences ("베이즈 정리를" gave "이즈"),
        # and a word can be a noun in one place and an adverb in the other ("각각"). Found in the first test.
        both = support + " " + " ".join(allowed)
        ok_ko, flat = set(ko_units(both)), _flat(both)
        for u in ko_units(text):
            if has_hangul(u) and len(u) >= 2 and u not in ok_ko and u not in flat and u not in out:
                out.append(u)
    return out


def _flat(s: str) -> str:
    """Text without time marks, confidence marks, punctuation and spaces (Korean spacing varies)."""
    s = re.sub(r"\[\d+:\d\d\|[\d.]+s\]", " ", s)
    return re.sub(r"[^a-z0-9가-힣]", "", s.lower())


def source_status(source: str | None, support: str, threshold: float = 85.0) -> str:
    """missing | too short | found | not found. Found = the quoted stretch occurs in the transcript or re-listens,
    allowing small differences (other punctuation or spacing, a word off) for quotes long enough to place;
    short quotes must occur exactly (a fuzzy match of a few characters is found almost anywhere)."""
    from rapidfuzz import fuzz

    if not (source or "").strip():
        return "missing"
    q, t = _flat(source), _flat(support)
    if len(q) < 4:
        return "too short"
    if q in t or (len(q) >= 8 and fuzz.partial_ratio(q, t) >= threshold):
        return "found"
    return "not found"


def source_found(source: str, support: str) -> bool:
    return source_status(source, support) == "found"


def completes_cut_sentence(text: str, raw: str) -> bool:
    """The transcript stops mid-sentence, but the explanation ends with a finished sentence that does not
    simply repeat how the transcript ends. (A model finished "...so it only captures" with a claim.)"""
    if not text.strip() or re.search(r"[.?!]\s*$", raw.strip()):
        return False
    t = text.strip()
    if t.endswith("…") or t.endswith("..."):
        return False
    last = [norm_tok(x) for x in re.split(r"(?<=[.?!])\s+", t)[-1].split() if norm_tok(x)]
    rtoks = [norm_tok(x) for x in raw.split() if norm_tok(x)]
    k = min(4, len(last))
    return not (k and last[-k:] == rtoks[-k:])


def _label(s: str | None) -> str:
    """A decision's words without the marks and punctuation copied along from the transcript ("⟨Sigma,⟩")."""
    return re.sub(r"[⟨⟩]", "", s or "").strip().strip(".,;:!?\"'").strip()


def heard_in(heard: str, support: str) -> bool:
    """The heard words occur in the support text as consecutive words (not merely as letters somewhere:
    a one-letter "P" would otherwise match any p in the transcript)."""
    h = [norm_tok(x) for x in heard.split() if norm_tok(x)]
    s = [norm_tok(x) for x in support.split() if norm_tok(x)]
    if has_hangul(heard) and len("".join(h)) >= 2:
        # Korean attaches particles to words ("큐러닝을"), so match the characters, not whole words
        return "".join(h) in "".join(s)
    return bool(h) and any(s[i:i + len(h)] == h for i in range(len(s) - len(h) + 1))


def check_section(sentences: list[str], raw: str, heard: str = "", decisions: list[dict] | None = None,
                  sources: list[str | None] | None = None, language: str | None = None) -> dict:
    """Trail for a whole section. Found by an agent using the MCP tools: checking each sentence against the
    transcript of its own (estimated) time range flagged every sentence that ended mid-transcript-sentence, and a
    decision was rejected for sentences that merely repeated the decided word. So the unit is the section:
    decisions are valid if what was heard is in the section transcript (or a re-listen), every sentence is checked
    against the whole section, and only the last sentence can "finish a cut sentence" (where the section ends)."""
    decisions = decisions or []
    support = raw + " " + heard
    valid, rejected = [], []
    for d in decisions:
        h, dd = _label(d.get("heard")), _label(d.get("decided"))
        if h and dd and heard_in(h, support):
            valid.append({"heard": h, "decided": dd, "reason": d.get("reason", ""), "sentence": d.get("sentence")})
        else:
            rejected.append({**d, "why": "the 'heard' words are not in this section's transcript or re-listens "
                                         "(copy them exactly as the transcript has them)"})
    srcs = [(sources[i] if sources and i < len(sources) else None) or "" for i in range(len(sentences))]
    for d in valid:
        d["sentence"] = _decision_sentence(d, sentences, srcs)
    # A declared decision covers the whole section (the decided word may be used again later), but its mark is
    # shown once, in the sentence it belongs to.
    allowed = {w for d in valid for w in d["decided"].split()}
    per = []
    for i, s in enumerate(sentences):
        last = i == len(sentences) - 1
        per.append({"unsupported": unsupported_words(s, support, allowed, language),
                    "completes_cut_sentence": completes_cut_sentence(s, raw) if last else False,
                    "source": srcs[i], "source_status": source_status(srcs[i], support)})
    return {"sentences": per, "decisions": valid, "rejected_decisions": rejected,
            "changes": diff_changes(raw, " ".join(sentences))}


def _decision_sentence(d: dict, sentences: list[str], sources: list[str]) -> int | None:
    """1-based sentence a decision belongs to: the one the writer named, else the first whose source quote contains
    the heard words, else the first that uses the decided words. In the first Korean test the mark went to the first
    sentence using the word anywhere in the section, so a sentence whose transcript already said "알람이" was shown
    as {알람이|원문: 연락이}."""
    k = d.get("sentence")
    if isinstance(k, int) and 1 <= k <= len(sentences) and d["decided"] in sentences[k - 1]:
        return k
    uses = [i + 1 for i, s in enumerate(sentences) if d["decided"] in s]
    for i in uses:
        if sources[i - 1] and heard_in(d["heard"], sources[i - 1]):
            return i
    return uses[0] if uses else None  # None: no sentence shows the decided words, so the mark would be lost


def check_sentence(text: str, raw: str, heard: str = "", decisions: list[dict] | None = None) -> dict:
    """Trail for one explanation sentence against the transcript of its time range."""
    decisions = decisions or []
    valid, rejected = [], []
    for d in decisions:
        h, dd = _label(d.get("heard")), _label(d.get("decided"))
        if h and dd and heard_in(h, raw + " " + heard):
            valid.append({"heard": h, "decided": dd, "reason": d.get("reason", "")})
        else:
            rejected.append({**d, "why": "the 'heard' text is not in the transcript of this time range"})
    allowed = {w for d in valid for w in d["decided"].split()}
    return {
        "changes": diff_changes(raw, text),
        "unsupported": unsupported_words(text, raw + " " + heard, allowed),
        "decisions": valid,
        "rejected_decisions": rejected,
        "completes_cut_sentence": completes_cut_sentence(text, raw),
    }


def render(text: str, trail: dict, notes: list[str] | None = None) -> str:
    """Markdown for study: decisions as {decided|원문: heard}, unsupported words as ⟪…⟫, notes as [보충: …]."""
    out = text
    for d in trail["decisions"]:
        pat = r"(?<![A-Za-z0-9{])" + re.escape(d["decided"]) + r"(?![A-Za-z0-9|])"
        out = re.sub(pat, "{" + d["decided"] + "|원문: " + d["heard"] + "}", out, count=1)
    for w in sorted(set(trail["unsupported"]), key=len, reverse=True):
        if has_hangul(w):  # Korean particles follow the noun directly ("모델은"): no word boundary after it
            out = re.sub(r"(?<![⟪{|])(" + re.escape(w) + r")(?![⟫}])", r"⟪\1⟫", out)
            continue
        out = re.sub(r"(?<![⟪{|\w])(" + re.escape(w) + r")(?![\w⟫}])", r"⟪\1⟫", out, flags=re.I)
    if trail["completes_cut_sentence"]:
        out += " ⟪문장 완성: 원문은 여기서 끊김⟫"
    for n in notes or []:
        if n.strip():
            out += f" [보충: {n.strip()}]"
    return out
