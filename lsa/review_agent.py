"""Review agent: find spans a listener cannot be sure of, check them, and hand the hard ones to a person.

Pipeline on a Whisper transcript (D3: the default transcription):
  1. detect_spans (code, no LLM) proposes candidate spans:
       - low recognition confidence (word probability < LOW_PROB)
       - notation slots: a word sitting between single-letter symbols, as in "P ___ given Z",
         where a symbol name (theta, phi, ...) is easily heard as an ordinary word
       - near-misses of slide terms: spelled like a slide term but not equal to it
  2. For each span the LLM agent can
       listen_again()       re-transcribe the original audio around the span (±2 s),
                            primed with the aligned slide's title and terms
       search_slides(query) look the span up in the whole deck
       decide(action, ...)  keep | fix | ask_human
     Every step goes into a trace.
  3. A fix is applied only if the replacement is supported by what the agent heard again
     or by a slide it looked at, and passes the same edit guard as the corrector.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field, asdict

import numpy as np
from rapidfuzz import fuzz

from lsa.agent import SlideIndex
from lsa.audio import SAMPLE_RATE
from lsa.correct import chat, slide_block

LOW_PROB = 0.7
_FUNC = {"of", "given", "and", "the", "a", "is", "to", "in", "this", "that", "or", "we", "it", "so"}


@dataclass
class Word:
    i: int
    start: float
    end: float
    text: str
    prob: float


@dataclass
class Span:
    first: int  # word index (inclusive)
    last: int
    reasons: list[str]

    def text(self, words: list[Word]) -> str:
        return " ".join(w.text for w in words[self.first:self.last + 1])


@dataclass
class Decision:
    span: Span
    action: str  # keep | fix | ask_human
    replacement: str = ""
    candidates: list[str] = field(default_factory=list)
    reason: str = ""
    applied: bool = False
    refused: str = ""
    trace: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["span"] = asdict(self.span)
        return d


def words_from_segments(segments: list[dict]) -> list[Word]:
    out = []
    for s in segments:
        for w in s.get("words", []):
            t = w["word"].strip()
            if t:
                out.append(Word(len(out), w["start"], w["end"], t, w["prob"]))
    return out


def _bare(t: str) -> str:
    return re.sub(r"[^A-Za-z0-9가-힣]", "", t)


def _stem(t: str) -> str:
    return re.sub(r"(ies|es|s|ed|ing)$", "", t)


def detect_spans(words: list[Word], slide_terms: set[str], low_prob: float = LOW_PROB) -> list[Span]:
    """Candidate spans. Tuned on the development part of the lecture only (outside the evaluation clips):
    common words are flagged only at very low confidence, and near-misses only for uncommon words."""
    from lsa.slides import _zipf

    flags: dict[int, list[str]] = {}
    bare = [_bare(w.text) for w in words]
    for k, w in enumerate(words):
        b = bare[k]
        if not b:
            continue
        common = _zipf(b.lower()) >= 4.5 and not re.search(r"[가-힣]", b)
        if w.prob < (0.3 if common else low_prob):
            flags.setdefault(k, []).append(f"low confidence {w.prob:.2f}")
        # notation slot: an ordinary word right after a single-letter symbol, with another
        # single letter or "given"/"of" within the next two words  (P ___ given Z, Q ___ Z)
        if len(b) > 1 and b.lower() not in _FUNC and k > 0 and len(bare[k - 1]) == 1 and bare[k - 1].isalpha():
            nxt = [x.lower() for x in bare[k + 1:k + 3]]
            if any((len(x) == 1 and x.isalpha()) or x in ("given", "of") for x in nxt):
                flags.setdefault(k, []).append("notation slot")
        # near-miss of a slide term
        low = b.lower()
        if len(low) >= 4 and not common and low not in slide_terms:
            near = [t for t in slide_terms if abs(len(t) - len(low)) <= 3 and _stem(t) != _stem(low)
                    and fuzz.ratio(low, t) >= 80]
            if near:
                flags.setdefault(k, []).append(f"close to slide term '{near[0]}'")
    spans: list[Span] = []
    for k in sorted(flags):
        if spans and k - spans[-1].last <= 2 and k - spans[-1].first < 5:
            spans[-1].last = k
            spans[-1].reasons += flags[k]
        else:
            spans.append(Span(k, k, list(flags[k])))
    return spans


AGENT_SYSTEM = """You review a speech-recognition transcript of a university lecture on computer vision
(English, some Korean). You are given one suspicious span. Your job is NOT to make the text look nice:
it is to decide whether the span is what the lecturer said.

You can:
- listen_again: re-transcribe the original audio around the span. Use it first when the span may be misheard.
- search_slides: look a term up in the lecture slides (for spelling and notation).
- decide: finish with one action:
    keep       - the span is right (or the difference does not matter)
    fix        - you are confident what was said; give the exact replacement text for the span
    ask_human  - it is probably wrong or ambiguous (for example a math symbol name like theta/phi
                 that sounds like an ordinary word) and you cannot be sure; give your best candidates
Only choose fix when listening again or a slide clearly supports it. When in doubt, ask_human:
a person will listen to it, which is better than a confident wrong fix."""

TOOLS = [
    {"type": "function", "function": {"name": "listen_again", "description": "Re-transcribe the original audio around the span (±2 s).",
                                      "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "search_slides", "description": "Search the lecture deck for a term.",
                                      "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "decide", "description": "Finish with keep, fix, or ask_human.",
                                      "parameters": {"type": "object", "properties": {
                                          "action": {"type": "string", "enum": ["keep", "fix", "ask_human"]},
                                          "replacement": {"type": "string"},
                                          "candidates": {"type": "array", "items": {"type": "string"}},
                                          "reason": {"type": "string"}},
                                          "required": ["action", "reason"]}}},
]


class Listener:
    """Re-transcribe short audio windows with Whisper, primed with slide terms."""

    def __init__(self, audio: np.ndarray, model: str = "large-v3", language: str | None = "en"):
        from lsa.stt import get_model

        self.audio = audio
        self.model = get_model(model)
        self.language = language

    def listen(self, start: float, end: float, prompt: str | None = None) -> tuple[str, float]:
        # No prompt by default: on short windows a slide-title prompt made Whisper repeat the
        # titles instead of transcribing ("Generative Models and Generative Models ..."), seen
        # on the development part of the lecture. Same failure as D1's deck-wide hints.
        a = self.audio[int(max(start - 3, 0) * SAMPLE_RATE):int((end + 3) * SAMPLE_RATE)]
        segs, _ = self.model.transcribe(a, language=self.language, beam_size=5, word_timestamps=True,
                                        condition_on_previous_text=False,
                                        initial_prompt=prompt[:400] if prompt else None)
        segs = list(segs)
        words = [w for s in segs for w in (s.words or [])]
        conf = float(np.mean([w.probability for w in words])) if words else 0.0
        return " ".join(s.text.strip() for s in segs), round(conf, 3)


def _norm_words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9가-힣]+", s.lower())


def fix_guard(original: str, replacement: str, heard: list[str], slides_text: str) -> str:
    """Accept a fix only with audio evidence, or as a spelling fix of a sound-alike slide term.

    Seen on the development part of the lecture: the agent replaced "POX" (P of X) with a slide
    title it had just read. Slides alone cannot tell what was said; the recording can.
    """
    a, b = _norm_words(original), _norm_words(replacement)
    if not b or a == b:
        return "no change"
    if len(b) > len(a) + 3:
        return "adds words"
    from lsa.slides import _zipf

    # The re-listen covers a few seconds around the span, so it can contain unrelated words.
    # Swapping an everyday word for something that looks nothing like it is not a mishearing fix
    # (seen in development: "the" -> "baseboard").
    if (a and all(_zipf(x) >= 5.0 for x in a) and not re.search(r"[가-힣]", original)
            and fuzz.ratio(" ".join(a), " ".join(b)) < 40):
        return "replaces common words with unrelated ones"
    heard_words = set(w for h in heard for w in _norm_words(h))
    if heard and set(b) <= heard_words:
        return ""  # the re-listen contains every word ("POX" -> "p of x" may add words)
    if len(b) > len(a) + 1:
        return "adds words without audio evidence"
    if re.search(r"[가-힣]", original):
        return "transliteration fix without audio evidence"
    if (len(b) == len(a) and fuzz.ratio(" ".join(a), " ".join(b)) >= 60
            and set(b) <= set(_norm_words(slides_text))):
        return ""  # spelling fix: same length, sounds alike, and the slide spells it this way
    return "no audio evidence and not a sound-alike slide spelling"


def review_span(span: Span, words: list[Word], slides_here, index: SlideIndex, listener: Listener,
                max_steps: int = 4) -> Decision:
    lo, hi = max(span.first - 12, 0), min(span.last + 13, len(words))
    before = " ".join(w.text for w in words[lo:span.first])
    after = " ".join(w.text for w in words[span.last + 1:hi])
    target = span.text(words)
    messages = [
        {"role": "system", "content": AGENT_SYSTEM},
        {"role": "user", "content": (f"Slides shown around this time:\n{slide_block(slides_here)[:3000]}\n\n"
                                     f"Transcript: ...{before} [[{target}]] {after}...\n"
                                     f"The suspicious span is inside [[ ]]. Why it was flagged: {', '.join(span.reasons)}.")},
    ]
    trace: list[dict] = []
    evidence = slide_block(slides_here)
    heard: list[str] = []
    decision = None
    for _ in range(max_steps):
        msg = chat(messages, tools=TOOLS, num_ctx=12288)["message"]
        messages.append(msg)
        calls = msg.get("tool_calls") or []
        if not calls:
            trace.append({"step": "no_tool", "text": (msg.get("content") or "")[:200]})
            break
        for call in calls:
            name = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            if isinstance(args, str):
                args = json.loads(args)
            if name == "listen_again":
                text, conf = listener.listen(words[span.first].start, words[span.last].end)
                heard.append(text)
                trace.append({"step": "listen_again", "heard": text, "confidence": conf})
                messages.append({"role": "tool", "content": (
                    f"Heard again, a few seconds before and after the span (confidence {conf}): {text}\n"
                    "Only the part that lines up with the span matters; the rest is the surrounding speech.")})
            elif name == "search_slides":
                found = index.search(args.get("query", ""))
                evidence += "\n" + slide_block(found)
                trace.append({"step": "search_slides", "query": args.get("query", ""),
                              "found": [f"slide {s.number} {s.title[:40]}" for s in found]})
                messages.append({"role": "tool", "content": slide_block(found)[:3000] or "no slide mentions it"})
            elif name == "decide":
                decision = args
                trace.append({"step": "decide", **{k: args.get(k) for k in ("action", "replacement", "candidates", "reason")}})
        if decision:
            break
    if not decision:
        decision = {"action": "ask_human", "reason": "agent did not decide", "candidates": []}
    d = Decision(span, decision.get("action", "ask_human"), decision.get("replacement", "") or "",
                 decision.get("candidates", []) or [], decision.get("reason", ""), trace=trace)
    if d.action == "fix":
        d.refused = fix_guard(target, d.replacement, heard, evidence)
        if d.refused:
            # not supported: a person should look at it instead of a silent change
            d.trace.append({"step": "guard", "refused": d.refused})
            d.action, d.candidates = "ask_human", [d.replacement] + d.candidates
        else:
            d.applied = True
    return d


def apply_decisions(words: list[Word], decisions: list[Decision]) -> str:
    out = [w.text for w in words]
    for d in decisions:
        if d.applied:
            out[d.span.first] = d.replacement
            for k in range(d.span.first + 1, d.span.last + 1):
                out[k] = ""
    return " ".join(t for t in out if t)
