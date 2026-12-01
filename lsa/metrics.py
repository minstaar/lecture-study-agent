"""Transcript accuracy: word error rate and slide-term error rate."""

from __future__ import annotations

import re
from dataclasses import dataclass

import jiwer

_CONTRACTIONS = {"'s": "s", "n't": "nt", "'re": "re", "'ll": "ll", "'ve": "ve", "'d": "d", "'m": "m"}


def normalize(text: str) -> str:
    """Lowercase, drop punctuation, split code identifiers.

    Applied identically to reference and hypothesis. Underscores and hyphens
    become spaces so "mult_iter", "mult-iter" and "mult iter" compare equal;
    camelCase is split for the same reason ("isPalindrome" -> "is palindrome").
    """
    text = re.sub(r"\[[A-Z ]+\]", " ", text)  # caption tags such as [INAUDIBLE]
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    text = text.lower().replace("’", "'")
    for k, v in _CONTRACTIONS.items():
        text = text.replace(k, v)
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)  # 1,000 -> 1000
    text = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text)  # keep decimal points
    # Hangul is kept: in a mixed Korean/English lecture, "칸볼루션" for "convolution"
    # is exactly the error we need to see, and the lecturer also speaks Korean.
    text = re.sub(r"[^a-z0-9가-힣. ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def error_type(got: str) -> str:
    """Kind of term error, from what the transcript has where the term should be."""
    if not got.strip():
        return "누락"
    if re.search(r"[가-힣]", got):
        return "음차"  # written in Hangul by sound, e.g. 칸볼루션
    return "오인식"  # another English word, e.g. discliminative, big learning


@dataclass
class Score:
    wer: float
    words: int
    term_errors: int
    term_total: int
    nonterm_wer: float
    substitutions: int = 0
    deletions: int = 0
    insertions: int = 0

    @property
    def ter(self) -> float:
        return self.term_errors / self.term_total if self.term_total else 0.0


def score(reference: str, hypothesis: str, terms: set[str]) -> Score:
    ref, hyp = normalize(reference), normalize(hypothesis)
    out = jiwer.process_words(ref, hyp)
    ref_words = out.references[0]
    term_err = term_tot = nonterm_err = nonterm_tot = 0
    for chunk in out.alignments[0]:
        for i in range(chunk.ref_start_idx, chunk.ref_end_idx):
            is_term = ref_words[i] in terms
            wrong = chunk.type != "equal"
            if is_term:
                term_tot += 1
                term_err += wrong
            else:
                nonterm_tot += 1
                nonterm_err += wrong
    return Score(out.wer, len(ref_words), term_err, term_tot,
                 nonterm_err / nonterm_tot if nonterm_tot else 0.0,
                 out.substitutions, out.deletions, out.insertions)


@dataclass
class TermScore:
    """Term accuracy for a clip whose gold is a list of the terms actually spoken."""
    spoken: int  # term occurrences in the gold list
    found: int  # of those, how many the transcript has
    extra: int  # domain-term occurrences in the transcript beyond what was spoken (over-correction)
    missed: dict  # term -> times missed
    added: dict  # term -> times added without being spoken

    @property
    def recall(self) -> float:
        return self.found / self.spoken if self.spoken else 0.0


def _count(text: str, phrase: str) -> int:
    return len(re.findall(rf"(?<![a-z0-9가-힣]){re.escape(phrase)}(?![a-z0-9가-힣])", text))


def score_terms(gold_terms: list[str], hypothesis: str, candidates: set[str]) -> TermScore:
    """Count-based term scoring inside one short clip.

    gold_terms: every domain term the lecturer said in the clip, one entry per time said.
    candidates: domain terms that could be inserted (slide terms + gold terms); any of
    them appearing more often than spoken counts as an over-correction.
    """
    from collections import Counter

    gold = Counter(normalize(t) for t in gold_terms)
    terms = sorted({normalize(c) for c in candidates} | set(gold), key=lambda t: (-len(t.split()), -len(t)))
    terms = [t for t in terms if t]
    # Count longest terms first and blank out what they matched, so "encoder" is not
    # counted again inside "encoder decoder" (in the gold list and in the transcript alike).
    hyp = normalize(hypothesis)
    hyp_counts = {}
    for t in terms:
        pat = rf"(?<![a-z0-9가-힣]){re.escape(t)}(?![a-z0-9가-힣])"
        hyp_counts[t] = len(re.findall(pat, hyp))
        hyp = re.sub(pat, " | ", hyp)
    found, missed = 0, {}
    for term, n in gold.items():
        k = min(hyp_counts.get(term, 0), n)
        found += k
        if k < n:
            missed[term] = n - k
    added = {}
    for term in terms:
        excess = hyp_counts[term] - gold.get(term, 0)
        if excess > 0:
            added[term] = excess
    return TermScore(sum(gold.values()), found, sum(added.values()), missed, added)


def term_mistakes(reference: str, hypothesis: str, terms: set[str]) -> list[tuple[str, str]]:
    """(reference term, what the hypothesis has there) for every missed term."""
    ref, hyp = normalize(reference), normalize(hypothesis)
    out = jiwer.process_words(ref, hyp)
    r, h = out.references[0], out.hypotheses[0]
    found = []
    for c in out.alignments[0]:
        if c.type == "equal":
            continue
        got = " ".join(h[c.hyp_start_idx:c.hyp_end_idx])
        for i in range(c.ref_start_idx, c.ref_end_idx):
            if r[i] in terms:
                found.append((r[i], got))
    return found
