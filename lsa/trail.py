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


def unsupported_words(text: str, support: str, allowed: set[str] = frozenset()) -> list[str]:
    """Content words and numbers in the text that occur in neither the support text nor `allowed`.
    "Content word" = a number, or a word uncommon enough not to be grammar (word frequency < 5.0)."""
    from wordfreq import zipf_frequency

    ok = {_stem(norm_tok(w)) for w in support.split()} | {_stem(norm_tok(w)) for w in allowed}
    out = []
    for tok in text.split():
        core = norm_tok(tok)
        if not core or re.search(r"[가-힣]", core):
            continue
        content = core.isdigit() or (len(core) > 2 and zipf_frequency(core, "en") < 5.0)
        if content and _stem(core) not in ok:
            out.append(tok.strip(".,;:!?()\"'"))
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


def check_sentence(text: str, raw: str, heard: str = "", decisions: list[dict] | None = None) -> dict:
    """Trail for one explanation sentence against the transcript of its time range."""
    decisions = decisions or []
    valid, rejected = [], []
    for d in decisions:
        h, dd = (d.get("heard") or "").strip(), (d.get("decided") or "").strip()
        if h and dd and norm_tok(h) and norm_tok(h) in norm_tok(raw + " " + heard):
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
        out = re.sub(r"(?<![⟪{|\w])" + re.escape(w) + r"(?![\w⟫}])", "⟪" + w + "⟫", out, count=1)
    if trail["completes_cut_sentence"]:
        out += " ⟪문장 완성: 원문은 여기서 끊김⟫"
    for n in notes or []:
        if n.strip():
            out += f" [보충: {n.strip()}]"
    return out
