"""Evidence-seeking correction: the model may look for more slides before deciding.

Compared with the one-shot corrector (lsa.correct.correct with aligned slides), the
agent starts from the same aligned slides but can take two kinds of actions:

  search_slides(query)  - re-retrieve slides for a suspected term that is not on the
                           slides it was given (alignment is right only ~77% of the time)
  submit(edits, uncertain) - finish: fix terms with evidence, and mark spans it cannot
                           resolve as [불확실: ...] instead of guessing

Every step is recorded in a trace so a person can see which evidence led to which
action. Re-transcribing audio is deliberately not an action yet.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field, asdict

from sklearn.feature_extraction.text import TfidfVectorizer

from lsa.correct import SYSTEM, apply_edits, chat, slide_block, Edit

AGENT_RULES = """

You can act before answering:
- Call search_slides with a query (for example the English word you think was said) when a word
  looks like a misrecognized technical term but the slides you have do not contain it.
- Call submit once at the end with your edits. Put a span in "uncertain" when it is probably a
  technical term but neither the transcript nor any slide lets you tell which one.
Only correct a term when a slide (or an unambiguous context) supports the correct spelling."""

TOOLS = [
    {"type": "function", "function": {
        "name": "search_slides",
        "description": "Search the whole lecture deck for slides that mention a term. Returns up to 3 slides.",
        "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "submit",
        "description": "Finish with the edits to apply and the spans to mark as uncertain.",
        "parameters": {"type": "object", "properties": {
            "edits": {"type": "array", "items": {"type": "object", "properties": {
                "original": {"type": "string"}, "corrected": {"type": "string"},
                "reason": {"type": "string"}, "evidence_slide": {"type": "integer"}},
                "required": ["original", "corrected", "reason"]}},
            "uncertain": {"type": "array", "items": {"type": "object", "properties": {
                "span": {"type": "string"}, "note": {"type": "string"}}, "required": ["span", "note"]}}},
            "required": ["edits", "uncertain"]}}},
]


@dataclass
class Step:
    action: str
    args: dict
    result: str = ""


@dataclass
class AgentResult:
    text_in: str
    text_out: str
    edits: list[Edit] = field(default_factory=list)
    uncertain: list[dict] = field(default_factory=list)
    trace: list[Step] = field(default_factory=list)
    seconds: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


class SlideIndex:
    def __init__(self, slides):
        self.slides = slides
        self.vec = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True,
                                   token_pattern=r"(?u)\b[A-Za-z][A-Za-z0-9_]+\b")
        self.m = self.vec.fit_transform([f"{s.title} {s.title} {s.text}" for s in slides])

    def search(self, query: str, k: int = 3):
        q = self.vec.transform([query])
        sims = (self.m @ q.T).toarray().ravel()
        top = sims.argsort()[::-1][:k]
        return [self.slides[i] for i in top if sims[i] > 0]


def run_agent(text: str, start_slides, index: SlideIndex, max_steps: int = 4) -> AgentResult:
    t0 = time.time()
    messages = [
        {"role": "system", "content": SYSTEM.split("Return JSON:")[0] + AGENT_RULES},
        {"role": "user", "content": f"Slides aligned to this part of the lecture:\n{slide_block(start_slides)}\n\nTranscript:\n{text}"},
    ]
    trace: list[Step] = []
    seen = list(start_slides)  # every slide the agent has looked at = its evidence
    final = None
    for _ in range(max_steps):
        msg = chat(messages, tools=TOOLS, num_ctx=12288)["message"]
        messages.append(msg)
        calls = msg.get("tool_calls") or []
        if not calls:
            trace.append(Step("answer_without_tool", {}, (msg.get("content") or "")[:300]))
            break
        for call in calls:
            name, args = call["function"]["name"], call["function"].get("arguments") or {}
            if isinstance(args, str):
                args = json.loads(args)
            if name == "search_slides":
                found = index.search(args.get("query", ""))
                seen += found
                result = slide_block(found) if found else "no slide mentions it"
                trace.append(Step("search_slides", args, ", ".join(f"slide {s.number} {s.title[:40]}" for s in found) or "none"))
                messages.append({"role": "tool", "content": result[:4000]})
            elif name == "submit":
                final = args
                trace.append(Step("submit", {"edits": len(args.get("edits", [])), "uncertain": len(args.get("uncertain", []))}))
        if final is not None:
            break
    if final is None:
        # ran out of steps: ask once more for a final answer without searching
        messages.append({"role": "user", "content": "Submit your final edits now."})
        msg = chat(messages, tools=[TOOLS[1]], num_ctx=12288)["message"]
        for call in msg.get("tool_calls") or []:
            if call["function"]["name"] == "submit":
                a = call["function"].get("arguments") or {}
                final = json.loads(a) if isinstance(a, str) else a
                trace.append(Step("submit", {"edits": len(final.get("edits", [])), "uncertain": len(final.get("uncertain", []))}))
    final = final or {"edits": [], "uncertain": []}
    out, edits = apply_edits(text, final.get("edits", []), evidence=slide_block(seen))
    uncertain = []
    for u in final.get("uncertain", []):
        span = u.get("span", "")
        if span and span in out and "[불확실" not in span:
            out = out.replace(span, f"[불확실: {span}]", 1)
            uncertain.append(u)
    for e in edits:
        trace.append(Step("guard", {"original": e.original, "corrected": e.corrected},
                          "applied" if e.applied else f"refused: {e.rejected}"))
    return AgentResult(text, out, edits, uncertain, trace, round(time.time() - t0, 1))
