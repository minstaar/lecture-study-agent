"""Trail for an explanation written from a transcript: what changed, and what has no source.

Everything here is a general principle, not a patch for a particular sentence. Earlier versions
(lsa/explain.py, kept for the experiment record) grew word lists and special cases tuned on the
evaluation clips (Greek letter names, a math vocabulary, "a"/"I" are not symbols, ...). They are
not used here.

  changes      every word-level difference between the transcript and the explanation (difflib)
  unsupported  content words and numbers found in neither the transcript nor the re-listen
  decisions    terms the writer says it decided from context; kept only if what it "heard" is in the transcript
  completed    the transcript stops mid-sentence but the explanation finishes the sentence
"""

from __future__ import annotations

import difflib
import re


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


def unsupported_words(text: str, support: str, allowed: set[str] = frozenset()) -> list[str]:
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
    return out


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


def heard_in(heard: str, support: str) -> bool:
    """The heard words occur in the support text as consecutive words (not merely as letters somewhere:
    a one-letter "P" would otherwise match any p in the transcript)."""
    h = [norm_tok(x) for x in heard.split() if norm_tok(x)]
    s = [norm_tok(x) for x in support.split() if norm_tok(x)]
    return bool(h) and any(s[i:i + len(h)] == h for i in range(len(s) - len(h) + 1))


def check_section(sentences: list[str], raw: str, heard: str = "", decisions: list[dict] | None = None) -> dict:
    """Trail for a whole section. Found by an agent using the MCP tools: checking each sentence against the
    transcript of its own (estimated) time range flagged every sentence that ended mid-transcript-sentence, and a
    decision was rejected for sentences that merely repeated the decided word. So the unit is the section:
    decisions are valid if what was heard is in the section transcript (or a re-listen), every sentence is checked
    against the whole section, and only the last sentence can "finish a cut sentence" (where the section ends)."""
    decisions = decisions or []
    support = raw + " " + heard
    valid, rejected = [], []
    for d in decisions:
        h, dd = (d.get("heard") or "").strip(), (d.get("decided") or "").strip()
        if h and dd and heard_in(h, support):
            valid.append({"heard": h, "decided": dd, "reason": d.get("reason", "")})
        else:
            rejected.append({**d, "why": "the 'heard' words are not in this section's transcript or re-listens"})
    allowed = {w for d in valid for w in d["decided"].split()}
    per = []
    for i, s in enumerate(sentences):
        last = i == len(sentences) - 1
        per.append({"unsupported": unsupported_words(s, support, allowed),
                    "completes_cut_sentence": completes_cut_sentence(s, raw) if last else False})
    return {"sentences": per, "decisions": valid, "rejected_decisions": rejected,
            "changes": diff_changes(raw, " ".join(sentences))}


def check_sentence(text: str, raw: str, heard: str = "", decisions: list[dict] | None = None) -> dict:
    """Trail for one explanation sentence against the transcript of its time range."""
    decisions = decisions or []
    valid, rejected = [], []
    for d in decisions:
        h, dd = (d.get("heard") or "").strip(), (d.get("decided") or "").strip()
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
        out = re.sub(r"(?<![⟪{|\w])(" + re.escape(w) + r")(?![\w⟫}])", r"⟪\1⟫", out, flags=re.I)
    if trail["completes_cut_sentence"]:
        out += " ⟪문장 완성: 원문은 여기서 끊김⟫"
    for n in notes or []:
        if n.strip():
            out += f" [보충: {n.strip()}]"
    return out
