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
    text = re.sub(r"[^a-z0-9. ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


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
