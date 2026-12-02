"""Correct technical-term errors in a lecture transcript with a local LLM (Ollama).

The model returns a list of edits instead of rewritten text, so every change is
visible, can be judged by a person, and nothing else in the transcript moves.

Conditions (see docs/eval_protocol_real.md):
  noslide  - transcript only
  aligned  - transcript + the aligned slide and its neighbours as evidence
"""

from __future__ import annotations

import json
import re
import urllib.request
from dataclasses import dataclass, field, asdict

OLLAMA = "http://localhost:11434/api/chat"
MODEL = "qwen3:8b"

SYSTEM = """You fix speech-recognition errors in a transcript of a university lecture on computer vision.
The lecture is in English with some Korean. The recognizer often writes English technical terms
by their sound in Korean letters (e.g. "칸볼루션" for "convolution") or as a similar-sounding wrong
English word (e.g. "discliminative" for "discriminative", "big learning" for "deep learning").

Rules:
- Only fix words that are a misrecognized technical term. A technical term is a name of a model,
  method, algorithm, math concept, or an English acronym used in the course.
- Keep everything else exactly as it is: fillers ("uh", "um"), repetitions, broken grammar,
  plural/singular mistakes, and Korean sentences. These are how the lecturer spoke, not errors.
- Do not translate Korean sentences. Do not add words that were not said. Do not summarize.
- "original" must be the shortest exact span (usually 1-4 words) copied character for character
  from the transcript, containing only the misrecognized term.
- If you are not sure what was said, do not guess: leave it unchanged.
Return JSON: {"edits": [{"original": str, "corrected": str, "reason": str}]}. Return {"edits": []} if nothing needs fixing."""

EDIT_SCHEMA = {
    "type": "object",
    "properties": {"edits": {"type": "array", "items": {
        "type": "object",
        "properties": {"original": {"type": "string"}, "corrected": {"type": "string"}, "reason": {"type": "string"}},
        "required": ["original", "corrected", "reason"]}}},
    "required": ["edits"],
}


@dataclass
class Edit:
    original: str
    corrected: str
    reason: str
    applied: bool = False
    rejected: str = ""  # why the guard refused it, if it did


@dataclass
class Correction:
    text_in: str
    text_out: str
    edits: list[Edit] = field(default_factory=list)
    seconds: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def chat(messages: list[dict], schema: dict | None = None, tools: list | None = None,
         num_ctx: int = 8192, model: str = MODEL, think: bool = False) -> dict:
    body = {"model": model, "messages": messages, "stream": False, "think": think,
            "options": {"temperature": 0, "seed": 0, "num_ctx": num_ctx}}
    if schema:
        body["format"] = schema
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode("utf-8"))


def slide_block(slides) -> str:
    return "\n\n".join(f"[slide {s.number}] {s.title}\n{s.text[:1500]}" for s in slides)


_FILLERS = {"uh", "um", "uhm", "ah", "er", "어", "음", "그"}


def _words(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9가-힣]+", s.lower()) if w not in _FILLERS]


def guard(original: str, corrected: str, text: str, evidence: str | None = None) -> str:
    """Deterministic check on an LLM edit. Returns a rejection reason, or "" to accept.

    The model is told to fix only misrecognized terms, but small models still drop
    fillers or rewrite sentences. Those edits are refused here, in code, so the
    transcript keeps what the lecturer actually said.
    """
    if not original or original == corrected:
        return "no change"
    if original not in text:
        return "original not found in transcript"
    a, b = _words(original), _words(corrected)
    if a == b:
        return "only fillers/punctuation changed"
    if not set(b) - set(a):
        return "only deletes words"
    if len(b) > len(a) + 3:
        return "adds too many words"
    # A recognition error sounds like the real word. English-to-English fixes must look
    # alike ("discliminative"->"discriminative", "branch vector"->"branch factor"); a fix
    # that swaps in an unrelated word ("alignment parameters"->"registration") is a rewrite.
    # Hangul transliterations cannot be compared letter by letter, so they skip this check.
    if not re.search(r"[가-힣]", original):
        from rapidfuzz import fuzz

        ca, cb = list(a), list(b)  # compare only the part that changed
        while ca and cb and ca[0] == cb[0]:
            ca, cb = ca[1:], cb[1:]
        while ca and cb and ca[-1] == cb[-1]:
            ca, cb = ca[:-1], cb[:-1]
        # Single-word swaps can look unlike the original ("big"->"deep") and are left to
        # the slide-evidence check; replacing several words with unrelated ones is a rewrite.
        if len(ca) >= 2 and cb and fuzz.ratio(" ".join(ca), " ".join(cb)) < 50:
            return "does not sound like the original"
    if evidence is not None:
        # slide-grounded conditions: every word the edit introduces must appear on a slide it saw
        ev = set(_words(evidence))
        missing = [w for w in set(b) - set(a) if w not in ev]
        if missing:
            return "not on the slides: " + " ".join(sorted(missing))
    return ""


def apply_edits(text: str, raw_edits: list[dict], evidence: str | None = None) -> tuple[str, list[Edit]]:
    out, edits = text, []
    for e in raw_edits:
        ed = Edit(e.get("original", ""), e.get("corrected", ""), e.get("reason", ""))
        ed.rejected = guard(ed.original, ed.corrected, out, evidence)
        if not ed.rejected:
            out = out.replace(ed.original, ed.corrected, 1)
            ed.applied = True
        edits.append(ed)
    return out, edits


def correct(text: str, slides=None, model: str = MODEL) -> Correction:
    import time

    user = f"Transcript:\n{text}"
    if slides:
        user = f"Lecture slides shown while this was said (use them as evidence for term spelling):\n{slide_block(slides)}\n\n" + user
    t0 = time.time()
    resp = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}], schema=EDIT_SCHEMA, model=model)
    content = resp["message"]["content"]
    try:
        raw = json.loads(content).get("edits", [])
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", content, re.S)
        raw = json.loads(m.group(0)).get("edits", []) if m else []
    out, edits = apply_edits(text, raw, evidence=slide_block(slides) if slides else None)
    return Correction(text, out, edits, round(time.time() - t0, 1))
