"""Two layers for studying a lecture recording.

Raw layer (no agent, text never changed)
    Whisper words with timestamps and confidence, plus flags from code rules
    (lsa.review_agent.detect_spans: low confidence, notation slots, near-misses).

Explanation layer (agent)
    A coherent explanation of what the lecturer explained, written by a local LLM that may
    listen to the recording again and search the slides. It has wide authority to rewrite,
    but must leave a trail:
      - every sentence carries the time range it comes from
      - a term or symbol decided from context, not from the sound, is written {decision|원문: heard}
      - anything the lecturer did not say goes in [보충: ...]
      - a part that cannot be understood is written [불명확 mm:ss] instead of guessed

Baseline for Q5: plain_rewrite() - same model and inputs, asked only to rewrite clearly.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field, asdict

from lsa.correct import chat, slide_block
from lsa.review_agent import Word, detect_spans


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def raw_layer_text(words: list[Word], flagged: set[int], every: float = 10.0) -> str:
    """Raw transcript for the model: a [mm:ss] mark every ~10 s, flagged words in ⟨ ⟩."""
    out, last = [], -1e9
    for w in words:
        if w.start - last >= every:
            out.append(f"[{mmss(w.start)}]")
            last = w.start
        out.append(f"⟨{w.text}⟩" if w.i in flagged else w.text)
    return " ".join(out)


SYSTEM = """You turn a speech-recognition transcript of a university lecture on computer vision into a study text.
The recording is a phone recording of an English lecture; the transcript has errors, dropped words, and
misheard math symbols (for example "theta" heard as "data", "phi" as "P"). Words in ⟨ ⟩ were flagged as
uncertain by the recognizer or sit where a math symbol is expected.

Write what the lecturer was explaining, as clear connected English sentences a student can study from.
You may fix broken grammar, join fragments, drop fillers and repetitions, and decide terms and symbols from
context. But leave a trail, exactly in this notation:
- When you decide a term or symbol from context rather than from what was heard, write {decision|원문: heard},
  e.g. "the decoder p_{theta|원문: data}(x|z)".
- Anything the lecturer did not say (your own explanation, a definition you add) goes inside [보충: ...].
- If a part cannot be understood even with context, write [불명확 mm:ss] instead of guessing.
- Do not add content the lecturer did not explain outside [보충: ...]. Do not summarize away steps he explained.

Tools: listen_again(start, end) re-transcribes the recording for a time range (seconds) without any hints;
use it for flagged words that matter for the meaning. search_slides(query) looks up the lecture slides
(notation, spelling). Finish with submit(sentences), each sentence with the start and end time (seconds)
of the transcript part it comes from."""

TOOLS = [
    {"type": "function", "function": {"name": "listen_again", "description": "Re-transcribe the recording between start and end (seconds), no hints.",
                                      "parameters": {"type": "object", "properties": {"start": {"type": "number"}, "end": {"type": "number"}},
                                                     "required": ["start", "end"]}}},
    {"type": "function", "function": {"name": "search_slides", "description": "Search the lecture slides for a term.",
                                      "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "submit", "description": "Finish with the study text, one entry per sentence.",
                                      "parameters": {"type": "object", "properties": {"sentences": {"type": "array", "items": {
                                          "type": "object", "properties": {"text": {"type": "string"}, "start": {"type": "number"}, "end": {"type": "number"}},
                                          "required": ["text", "start", "end"]}}}, "required": ["sentences"]}}},
]


@dataclass
class Explanation:
    start: float
    end: float
    sentences: list[dict]
    trace: list[dict] = field(default_factory=list)
    seconds: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def _sentences_ok(sents, start: float, end: float) -> list[dict]:
    out = []
    for s in sents or []:
        if not isinstance(s, dict) or not str(s.get("text", "")).strip():
            continue
        try:
            a, b = float(s.get("start", start)), float(s.get("end", end))
        except (TypeError, ValueError):
            a, b = start, end
        a, b = min(max(a, start), end), min(max(b, start), end)
        out.append({"text": str(s["text"]).strip(), "start": round(a, 1), "end": round(max(a, b), 1)})
    return out


def explain(words: list[Word], slides_here, index, listener, slide_terms: set[str],
            max_steps: int = 8, think: bool = True) -> Explanation:
    t0 = time.time()
    start, end = words[0].start, words[-1].end
    spans = detect_spans(words, slide_terms)
    # detect_spans indexes positions in this list; the raw text marks words by their global index
    flagged = {words[k].i for s in spans for k in range(s.first, s.last + 1)}
    raw = raw_layer_text(words, flagged)
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Slides shown around this time:\n{slide_block(slides_here)[:4000]}\n\n"
                                            f"Transcript ({mmss(start)}–{mmss(end)}, times are [mm:ss]):\n{raw}"}]
    trace, result = [], None
    for _ in range(max_steps):
        msg = chat(messages, tools=TOOLS, num_ctx=16384, think=think)["message"]
        messages.append(msg)
        calls = msg.get("tool_calls") or []
        if not calls:
            trace.append({"step": "no_tool", "text": (msg.get("content") or "")[:300]})
            messages.append({"role": "user", "content": "Call submit with the sentences now."})
            continue
        for call in calls:
            name = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            if isinstance(args, str):
                args = json.loads(args)
            if name == "listen_again":
                a, b = float(args.get("start", start)), float(args.get("end", end))
                a, b = max(a, start - 5), min(b, end + 5)
                text, conf = listener.listen(a + 3, max(a + 3, b - 3))  # listen() pads ±3 s
                trace.append({"step": "listen_again", "start": round(a, 1), "end": round(b, 1), "heard": text, "confidence": conf})
                messages.append({"role": "tool", "content": f"Heard again {mmss(a)}–{mmss(b)} (confidence {conf}): {text}"})
            elif name == "search_slides":
                found = index.search(args.get("query", ""))
                trace.append({"step": "search_slides", "query": args.get("query", ""),
                              "found": [f"slide {s.number} {s.title[:40]}" for s in found]})
                messages.append({"role": "tool", "content": slide_block(found)[:3000] or "no slide mentions it"})
            elif name == "submit":
                result = _sentences_ok(args.get("sentences"), start, end)
                trace.append({"step": "submit", "sentences": len(result)})
        if result:
            break
    return Explanation(start, end, result or [], trace, round(time.time() - t0, 1))



# ---------------------------------------------------------------------------
# v2: the trail is made by code, not by the model.
# Development (10:00-12:00, outside every evaluation clip) showed the model ignoring the tools
# and the notation: it summarised two minutes into five sentences, stamped every sentence with
# the same time, and added numbers nobody said ("256x256x3 = 196,608"), with no marks at all.
# So: code cuts ~20 s pieces and owns the times; code re-listens to pieces with flagged words;
# the model returns its rewrite plus a list of context decisions; code renders {decision|원문}
# and wraps content words found in neither the transcript nor the re-listen in ⟪ ⟫.

PIECE_SYSTEM = """You rewrite one short piece (about 20 seconds) of a speech-recognition transcript of a university
lecture on computer vision into clear English that a student can study from. The recording is a phone recording;
the transcript has errors and misheard math symbols ("theta" heard as "data", "phi" as "P"). Words in ⟨ ⟩ are uncertain.

Rewrite ONLY what the current piece says: fix grammar, join fragments, drop fillers. The previous and next
pieces are given only so you understand the context; do not rewrite them. If the current piece stops in the middle
of a sentence, end your text with "…" at the same point. Never finish a sentence the lecturer did not finish. Keep every step of the explanation;
do not summarise and do not add facts, numbers or definitions the lecturer did not say in this piece.
If you decide a term or symbol from context (it differs from what the transcript says), list it in "decisions"
with the exact transcript words in "heard". Put anything you want to add for the student about the subject in "notes" (it is shown
separately as an addition); do not write notes about the transcript or your rewriting. If the piece is unintelligible, return text "" and say so in notes.
Return JSON: {"text": str, "decisions": [{"heard": str, "decided": str}], "notes": [str]}"""

PIECE_SCHEMA = {"type": "object", "properties": {
    "text": {"type": "string"},
    "decisions": {"type": "array", "items": {"type": "object", "properties": {
        "heard": {"type": "string"}, "decided": {"type": "string"}}, "required": ["heard", "decided"]}},
    "notes": {"type": "array", "items": {"type": "string"}}},
    "required": ["text", "decisions", "notes"]}


def pieces(words: list[Word], length: float = 20.0) -> list[list[Word]]:
    out, cur = [], []
    for w in words:
        cur.append(w)
        if cur[-1].end - cur[0].start >= length and re.search(r"[.?!]$", w.text):
            out.append(cur)
            cur = []
        elif cur[-1].end - cur[0].start >= length * 2.25:  # ~45 s: give up waiting for a sentence end
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _stem(w: str) -> str:
    return re.sub(r"(ations?|ings?|ies|es|s|ed|al|ly)$", "", w)


def mark_unsupported(text: str, support: str, extra_ok: set[str] = frozenset()) -> tuple[str, int]:
    """Wrap runs of content words (and numbers) not found in the support text in ⟪ ⟫."""
    from lsa.slides import _zipf

    ok = {_stem(w) for w in re.findall(r"[a-z0-9]+", support.lower())} | {_stem(w) for w in extra_ok}
    words = text.split()
    flags = []
    for tok in words:
        core = re.sub(r"[^A-Za-z0-9]", "", tok).lower()
        content = bool(core) and (core.isdigit() or (_zipf(core) < 5.0 and len(core) > 2))
        flags.append(content and _stem(core) not in ok)
    out, i, n = [], 0, 0
    while i < len(words):
        if flags[i]:
            j = i
            while j + 1 < len(words) and flags[j + 1]:
                j += 1
            out.append("⟪" + " ".join(words[i:j + 1]) + "⟫")
            n += 1
            i = j + 1
        else:
            out.append(words[i])
            i += 1
    return " ".join(out), n


_META = re.compile(r"transcript|corrected|misheard|placeholder|assum|resolved|preserv|the lecturer('s)? (exact|original)|⟨", re.I)



_GREEK = {"alpha", "beta", "gamma", "delta", "epsilon", "theta", "lambda", "mu", "sigma", "phi", "psi", "pi", "nabla",
          "μ", "σ", "θ", "φ", "ψ", "π", "λ", "∇"}

# general math / machine-learning words a symbol is often read as ("0 V" -> "0 mean"), added to the slide vocabulary
_MATH_TERMS = {"mean", "variance", "covariance", "loss", "gradient", "probability", "density", "distribution", "likelihood",
               "prior", "posterior", "parameter", "parameters", "expectation", "entropy", "divergence", "integral",
               "derivative", "log", "sum", "product", "noise", "sample", "samples", "latent", "encoder", "decoder"}

_PROTECTED = re.compile(r"(\{[^{}]*\}|⟪[^⟪⟫]*⟫|\[보충:[^\]]*\]|\[불명확[^\]]*\])")


def _norm_tok(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def mark_unlisted_changes(text: str, raw: str, domain: set[str] = frozenset()) -> tuple[str, int]:
    """Mark words the model changed without listing them as a decision.

    Seen on the Q5 clips: "U" became "mu" and "both" became "loss" with no mark. A changed span is marked
    {new|원문: old} when it is short and touches a symbol or a word from the lecture's own vocabulary (the slides),
    so ordinary rewording ("allows", "determine") is left alone. Word frequency could not tell "loss" from "allows".
    """
    import difflib

    from lsa.slides import _zipf

    parts = _PROTECTED.split(text)
    # collect unprotected tokens with their location
    toks, where = [], []
    for pi, part in enumerate(parts):
        if _PROTECTED.fullmatch(part or ""):
            continue
        for ti, tok in enumerate(part.split()):
            toks.append(tok)
            where.append((pi, ti))
    out_norm = [_norm_tok(x) for x in toks]
    raw_words = raw.split()
    raw_norm = [_norm_tok(x) for x in raw_words]
    sm = difflib.SequenceMatcher(a=raw_norm, b=out_norm, autojunk=False)
    marks = {}  # (part, token) of first token -> (n tokens, original text)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op != "replace" or not (1 <= a1 - a0 <= 2) or not (1 <= b1 - b0 <= 2):
            continue
        old_w, new_w = raw_norm[a0:a1], out_norm[b0:b1]
        if not any(new_w):
            continue
        # a symbol change: a single-letter symbol on the transcript side becoming another letter, a Greek
        # letter name, or a lecture term ("C" -> "Z", "U" -> "mu", "V" -> "mean"). The English words "a" and "I"
        # are not symbols: treating them as symbols produced marks like {a|원문: the}.
        def _sym(x: str) -> bool:
            return len(x) == 1 and x.isalpha() and x not in ("a", "i")
        old_sym = any(_sym(x) for x in old_w)
        new_symbolic = any(_sym(x) or x in _GREEK or (x in domain) for x in new_w)
        symbolish = old_sym and new_symbolic
        # a symbol swap (C -> Z) is a change even if the new symbol appears elsewhere in the piece
        # (seen on fresh clips: "the C" became "the Z" unmarked because Z occurs earlier in the piece)
        if not symbolish and set(new_w) <= set(raw_norm):
            continue
        if [_stem(x) for x in old_w] == [_stem(x) for x in new_w]:
            continue  # singular/plural only ({model|원문: models})
        technical = any(x and x in domain for x in new_w)
        if symbolish or technical:
            label = " ".join(raw_words[a0:a1])
            # paraphrasing can pair the new word with an unrelated raw word ({maximum|원문: evaluation});
            # prefer the closest-spelled raw word within a few words when it is clearly closer
            if len(new_w) == 1 and not symbolish:
                from rapidfuzz import fuzz

                lo, hi = max(a0 - 5, 0), min(a1 + 5, len(raw_norm))
                best = max(range(lo, hi), key=lambda k: fuzz.ratio(raw_norm[k], new_w[0]))
                if fuzz.ratio(raw_norm[best], new_w[0]) >= 60 > fuzz.ratio(" ".join(old_w), new_w[0]):
                    label = raw_words[best]
                    if _stem(raw_norm[best]) == _stem(new_w[0]):
                        continue  # the closest raw word is the same word (plural/singular): reworded, not changed
            marks[where[b0]] = (b1 - b0, label)
    if not marks:
        return text, 0
    new_parts = list(parts)
    for pi, part in enumerate(parts):
        if _PROTECTED.fullmatch(part or ""):
            continue
        ws = part.split()
        res, ti = [], 0
        while ti < len(ws):
            if (pi, ti) in marks:
                n, old = marks[(pi, ti)]
                span = " ".join(ws[ti:ti + n])
                tail = re.search(r"[.,;:?!…]+$", span)
                core = span[:tail.start()] if tail else span
                res.append("{" + core + "|원문: " + old.strip(".,;:?!") + "}" + (tail.group(0) if tail else ""))
                ti += n
            else:
                res.append(ws[ti])
                ti += 1
        new_parts[pi] = " ".join(res)
    return re.sub(r"\s+", " ", " ".join(x.strip() for x in new_parts if x and x.strip())).strip(), len(marks)


def mark_unfinished(text: str, raw: str) -> tuple[str, bool]:
    """If the transcript piece stops mid-sentence but the text ends with a full stop, the model finished the
    sentence on its own (seen on the Q5 clips: "...so it only captures" became "...the essential structure,
    loss can be zero."). Mark that last sentence as unsupported."""
    if re.search(r"[.?!]\s*$", raw.strip()) or not text.strip():
        return text, False
    body = re.sub(r"(\s*\[보충:[^\]]*\])+\s*$", "", text)
    notes = text[len(body):]
    if body.rstrip().endswith("…"):
        return text, False
    m = re.search(r"(.*[.?!…]\s+)?(.+)$", body.strip(), re.S)
    head, last = (m.group(1) or ""), m.group(2)
    if "⟪" in last and last.strip().startswith("⟪"):
        return text, False
    # the last sentence only repeats how the transcript ends: nothing was completed
    last_toks = [_norm_tok(x) for x in last.split() if _norm_tok(x)]
    raw_toks = [_norm_tok(x) for x in raw.split() if _norm_tok(x)]
    k = min(4, len(last_toks))
    if k and last_toks[-k:] == raw_toks[-k:]:
        return text, False
    return (head + "⟪" + last.strip() + "⟫" + notes).strip(), True


def lecture_vocabulary(slides, slide_terms) -> set[str]:
    """Words of the lecture's own vocabulary, without everyday function words ("of", "with", "the"),
    which produced marks like {of|원문: data and}. Kept: "loss" (zipf 5.07), "mean"."""
    from lsa.slides import _zipf

    words = {_norm_tok(w) for s in slides for w in (s.title + " " + s.text).split()} | {_norm_tok(x) for x in slide_terms}
    return {w for w in words if w and len(w) > 1 and _zipf(w) < 6.0} | _MATH_TERMS


def render_decisions(text: str, decisions: list[dict], raw_plain: str) -> tuple[str, set[str]]:
    """Render the model's context decisions as {decided|원문: heard}, outside existing marks only."""
    from rapidfuzz import fuzz

    decided_words: set[str] = set()
    # the model sometimes lists several "heard" words for one decision ({V -> variance}, {variation -> variance}):
    # keep the one spelled most like the decision
    best: dict[str, dict] = {}
    for dcs in decisions or []:
        h = (dcs.get("heard") or "").replace("⟨", "").replace("⟩", "").strip()
        dd = (dcs.get("decided") or "").strip()
        if not h or not dd:
            continue
        k = dd.lower()
        if k not in best or fuzz.ratio(h.lower(), k) > fuzz.ratio(best[k]["heard"].lower(), k):
            best[k] = {"heard": h, "decided": dd}
    for dcs in best.values():
        h, dd = dcs["heard"], dcs["decided"]
        same = re.sub(r"[^a-z0-9]", "", h.lower()) == re.sub(r"[^a-z0-9]", "", dd.lower())
        if same or h.lower() not in raw_plain.lower():
            continue  # nothing was decided (case/hyphen only) or the "heard" text is not in the transcript
        d_toks = [_norm_tok(x) for x in dd.split() if _norm_tok(x)]
        h_toks = [_norm_tok(x) for x in h.split() if _norm_tok(x)]
        if [_stem(x) for x in d_toks] == [_stem(x) for x in h_toks]:
            continue  # singular/plural only ({model|원문: models})
        # Not filtered: decisions whose words already occur in the transcript. {maximum|원문: evaluation} (a dropped
        # filler) and {sample variance|원문: b in n} (a dropped "mean") look the same to code; dropping the filter
        # keeps a harmless extra mark in the first case so the second, a real error, stays visible.
        pat = r"(?<![A-Za-z0-9])" + re.escape(dd) + r"(?![A-Za-z0-9])"
        # only outside existing marks: a second decision used to land inside the first one's braces
        segs = re.split(r"(\{[^{}]*\})", text)
        for si, seg in enumerate(segs):
            if not seg.startswith("{") and re.search(pat, seg):
                segs[si] = re.sub(pat, "{" + dd + "|원문: " + h + "}", seg, count=1)
                decided_words |= set(re.findall(r"[a-z0-9]+", dd.lower()))
                break
        text = "".join(segs)
    return text, decided_words


def render_piece(data: dict, raw_plain: str, heard: str, domain: set[str], start: float) -> dict:
    """Turn the model's output for one piece into the study text with its trail. Pure code, so saved model
    outputs can be re-rendered when the marking rules change."""
    text = data.get("text", "") or ""
    text, decided_words = render_decisions(text, data.get("decisions", []), raw_plain)
    # mark content found in neither the transcript nor the re-listen
    rendered, n_unsup = [], 0
    for part in re.split(r"(\{[^{}]*\})", text):
        if part.startswith("{"):
            rendered.append(part)
        else:
            m, k = mark_unsupported(part, raw_plain + " " + heard, decided_words)
            rendered.append(m)
            n_unsup += k
    final = re.sub(r"\s+", " ", " ".join(x.strip() for x in rendered if x.strip())).strip()
    final = final.replace("⟨", "").replace("⟩", "")  # input flags copied by the model are not part of the text
    final, n_unlisted = mark_unlisted_changes(final, raw_plain, domain)
    final, unfinished = mark_unfinished(final, raw_plain)
    if not text.strip():
        final = f"[불명확 {mmss(start)}]"
    for note in data.get("notes", []) or []:
        if note.strip() and not _META.search(note):  # notes about the rewriting itself are not for the student
            final += f" [보충: {note.strip()}]"
    return {"text": final, "unsupported_runs": n_unsup, "unlisted_changes": n_unlisted, "unfinished_marked": unfinished,
            "model_text": data.get("text", ""), "raw": raw_plain, "notes": data.get("notes", []),
            "decisions": data.get("decisions", [])}


def explain_v2(words: list[Word], slides_here, listener, slide_terms: set[str], think: bool = True) -> Explanation:
    t0 = time.time()
    spans = detect_spans(words, slide_terms)
    flagged = {words[k].i for s in spans for k in range(s.first, s.last + 1)}
    sents, trace = [], []
    all_pieces = pieces(words)
    domain = lecture_vocabulary(slides_here, slide_terms)
    for pi, pc in enumerate(all_pieces):
        raw = " ".join(f"⟨{w.text}⟩" if w.i in flagged else w.text for w in pc)
        prev_raw = " ".join(w.text for w in all_pieces[pi - 1]) if pi > 0 else "(start of the excerpt)"
        next_raw = " ".join(w.text for w in all_pieces[pi + 1]) if pi + 1 < len(all_pieces) else "(end of the excerpt)"
        heard = ""
        if any(w.i in flagged for w in pc):
            heard, conf = listener.listen(pc[0].start, pc[-1].end)  # ±3 s, no hints
            trace.append({"step": "listen_again", "start": pc[0].start, "end": pc[-1].end, "heard": heard, "confidence": conf})
        user = (f"Slides shown around this time:\n{slide_block(slides_here)[:3000]}\n\n"
                f"Previous piece (context only): {prev_raw}\n\n"
                f"CURRENT piece to rewrite ({mmss(pc[0].start)}–{mmss(pc[-1].end)}):\n{raw}\n\n"
                f"Next piece (context only): {next_raw}")
        if heard:
            user += f"\n\nThe same audio transcribed again (a few seconds wider): {heard}"
        resp = chat([{"role": "system", "content": PIECE_SYSTEM}, {"role": "user", "content": user}],
                    schema=PIECE_SCHEMA, num_ctx=12288, think=think)
        try:
            data = json.loads(resp["message"]["content"])
        except json.JSONDecodeError:
            data = {"text": "", "decisions": [], "notes": ["(model output could not be read)"]}
        raw_plain = " ".join(w.text for w in pc)
        piece = render_piece(data, raw_plain, heard, domain, pc[0].start)
        piece.update({"start": round(pc[0].start, 1), "end": round(pc[-1].end, 1), "heard": heard})
        sents.append(piece)
    return Explanation(words[0].start, words[-1].end, sents, trace, round(time.time() - t0, 1))


def plain_rewrite_v2(words: list[Word], slides_here, think: bool = True) -> Explanation:
    """Baseline B with the same ~20 s pieces and times, but no re-listen, no decision list, no marks."""
    t0 = time.time()
    sents = []
    for pc in pieces(words):
        raw = " ".join(w.text for w in pc)
        resp = chat([{"role": "system", "content": "Rewrite this piece of a lecture transcript into clear English that a student can study from. Return JSON {\"text\": str}."},
                     {"role": "user", "content": f"Slides shown around this time:\n{slide_block(slides_here)[:3000]}\n\nTranscript piece:\n{raw}"}],
                    schema={"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
                    num_ctx=12288, think=think)
        try:
            text = json.loads(resp["message"]["content"]).get("text", "")
        except json.JSONDecodeError:
            text = ""
        sents.append({"text": text, "start": round(pc[0].start, 1), "end": round(pc[-1].end, 1)})
    return Explanation(words[0].start, words[-1].end, sents, [], round(time.time() - t0, 1))


PLAIN_SYSTEM = """You turn a speech-recognition transcript of a university lecture on computer vision into a study text.
Rewrite it as clear, connected English sentences that explain what the lecturer explained.
Return JSON: {"sentences": [{"text": str, "start": seconds, "end": seconds}]} with the time range each sentence comes from."""

PLAIN_SCHEMA = {"type": "object", "properties": {"sentences": {"type": "array", "items": {
    "type": "object", "properties": {"text": {"type": "string"}, "start": {"type": "number"}, "end": {"type": "number"}},
    "required": ["text", "start", "end"]}}}, "required": ["sentences"]}


def plain_rewrite(words: list[Word], slides_here, think: bool = True) -> Explanation:
    t0 = time.time()
    start, end = words[0].start, words[-1].end
    raw = raw_layer_text(words, set())
    resp = chat([{"role": "system", "content": PLAIN_SYSTEM},
                 {"role": "user", "content": f"Slides shown around this time:\n{slide_block(slides_here)[:4000]}\n\n"
                                             f"Transcript ({mmss(start)}–{mmss(end)}):\n{raw}"}],
                schema=PLAIN_SCHEMA, num_ctx=16384, think=think)
    content = resp["message"]["content"]
    try:
        sents = json.loads(content).get("sentences", [])
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", content, re.S)
        sents = json.loads(m.group(0)).get("sentences", []) if m else []
    return Explanation(start, end, _sentences_ok(sents, start, end), [], round(time.time() - t0, 1))
