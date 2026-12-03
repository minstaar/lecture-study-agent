"""MCP server: the lecture-study tools an AI agent (Claude Code, Claude Desktop, ...) can call.

The agent does the judging (what to re-listen to, which term was meant, how to explain); this server
does the work that must stay reliable: transcription and re-listening run locally on the GPU, the raw
transcript is never changed, and every saved explanation is checked against the transcript (lsa.trail).

Run (stdio):  python -m lsa.mcp_server
Prepare a lecture first:  python -m lsa.cli prepare --audio REC.m4a --slides A.pdf B.pdf --workdir DIR
"""

from __future__ import annotations

import functools
import json
import os
import time

from mcp.server.mcpserver import MCPServer

from lsa.lecture import Lecture

INSTRUCTIONS = """Tools for studying a recorded university lecture slide by slide. Lectures may be in any
language (English, Korean, ...); write the explanation in the language the user asks for.

Workflow: open_lecture -> list_sections -> for a section: get_section, then write an explanation and
save_explanation. Rules (from measured failures of earlier versions):
- Sections were matched to slides automatically. If a section's transcript is clearly about another slide,
  find it with search_slides and fix it with set_section_slide (split with from_time if the talk moves on
  mid-section). Slides without text (images) cannot be matched automatically at all.
- The transcript is a phone recording run through speech recognition. Words in ⟨ ⟩ were recognised with
  low confidence. Math symbols are often misheard ("theta" as "data", "phi" as "P"), and in a Korean lecture
  English terms are often written in Hangul.
- For flagged words that matter for the meaning, call listen_again on that time range before deciding.
- get_section lists `no_transcript` stretches (30 s+ without words). Quiet or distant speech is often
  dropped there; listen_again to find out whether the lecturer was talking.
  Listening again never uses hints: hints made the recogniser invent text.
- Write what the lecturer explained, in clear sentences. Do not summarise away steps.
- Every sentence has a `source`: the transcript words it explains, copied (a phrase to a sentence, without
  the [mm:ss|s] marks). It is how a reader finds what the sentence is based on, in any language.
- When you decide a term or symbol from context, list it in `decisions` with the exact transcript words in `heard`.
- Anything the lecturer did not say goes in `notes` (shown as [보충]). Never put it in a sentence.
- If the transcript stops mid-sentence, end your sentence with "…". Do not finish it.
- save_explanation returns warnings (words with no source, sources not found, finished cut sentences,
  rejected decisions). Fix them (revise_sentence for one sentence) and save again. If you still cannot tell
  what was said, tell the user the time so they can listen."""

server = MCPServer("lecture-study", instructions=INSTRUCTIONS)
_state: dict = {}


def _lecture() -> Lecture:
    if "lecture" not in _state:
        wd = os.environ.get("LSA_WORKDIR")
        if not wd:
            raise RuntimeError("No lecture open. Call open_lecture(workdir) first.")
        _state["lecture"] = Lecture(wd)
    return _state["lecture"]


def _summary(result) -> dict:
    """What the agent got back, short enough to read in a trace: warnings in full, the rest as sizes."""
    if isinstance(result, list):
        return {"items": len(result)}
    if not isinstance(result, dict):
        return {"value": str(result)[:200]}
    out = {}
    for k, v in result.items():
        if k in ("warnings", "path", "section", "slide", "auto_slide", "split_into", "loop_repairs"):
            out[k] = v
        elif isinstance(v, str):
            out[k] = v if len(v) <= 200 else f"<{len(v)} chars> " + v[:200]
        elif isinstance(v, (list, dict)):
            out[k] = f"<{len(v)} items>"
        else:
            out[k] = v
    return out


def traced(fn):
    """Append every tool call to <workdir>/trace.jsonl (time, tool, arguments, a summary of the result), so a
    reader can see what the agent did and why: what it re-listened to, which slides it moved, which warnings
    it was given and how it answered them."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        t0 = time.time()
        error = None
        try:
            result = fn(*args, **kwargs)
            return result
        except Exception as e:
            error, result = f"{type(e).__name__}: {e}", None
            raise
        finally:
            lec = _state.get("lecture")
            if lec is not None:
                rec = {"t": round(t0, 1), "tool": fn.__name__, "args": kwargs or list(args),
                       "seconds": round(time.time() - t0, 2)}
                rec.update({"error": error} if error else {"result": _summary(result)})
                with open(lec.wd / "trace.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return wrapper


@server.tool()
@traced
def open_lecture(workdir: str) -> dict:
    """Open a lecture prepared with `python -m lsa.cli prepare` (transcript + slide alignment)."""
    _state["lecture"] = Lecture(workdir)
    lec = _state["lecture"]
    return {"audio": lec.meta["audio"], "duration_min": round(lec.meta["duration"] / 60, 1),
            "slides": len(lec.deck), "sections": len(lec.meta["sections"]),
            "explained_sections": len(lec.explanations)}


@server.tool()
@traced
def list_sections() -> list[dict]:
    """Sections of the lecture in time order, each aligned to one slide, with how many words were recognised
    with low confidence and whether an explanation is already saved."""
    return _lecture().sections()


@server.tool()
@traced
def get_section(section_id: int) -> dict:
    """The raw transcript of one section (time marks as [mm:ss|seconds], low-confidence words in ⟨ ⟩) and the
    text of its slide. The transcript is never changed."""
    return _lecture().section(section_id)


@server.tool()
@traced
def listen_again(start: float, end: float) -> dict:
    """Re-transcribe the original recording between start and end (seconds), a few seconds wider, without
    hints. Use it for low-confidence words that matter. Takes a few seconds (first call loads the model)."""
    return _lecture().listen_again(start, end)


@server.tool()
@traced
def search_slides(query: str) -> list[dict]:
    """Find slides that mention a term (for spelling and notation). Slides help decide spelling; only the
    recording tells what was said."""
    return _lecture().search_slides(query)


@server.tool()
@traced
def save_explanation(section_id: int, sentences: list[dict], decisions: list[dict] | None = None,
                     notes: list[str] | None = None) -> dict:
    """Save the explanation of a section and get its trail back.

    sentences: [{"text": str, "source": copied transcript words it explains, "start": seconds, "end": seconds}]
               covering the section in order.
    decisions: [{"heard": exact transcript words, "decided": what you wrote instead, "reason": str,
                "sentence": 1-based sentence it belongs to (optional; else the sentence whose source has the heard words)}].
    notes: additions the lecturer did not say (shown as [보충]).
    Returns warnings to fix (words with no source, sources not found, finished cut sentences, rejected
    decisions) and the rendered markdown."""
    return _lecture().save_explanation(section_id, sentences, decisions or [], notes or [])


@server.tool()
@traced
def set_section_slide(section_id: int, slide: int, reason: str, from_time: float | None = None) -> dict:
    """Correct which slide a section belongs to, when the transcript clearly talks about another slide (find it
    with search_slides). The automatic alignment is often off in a lecture whose language differs from the
    slides'. With from_time (seconds) inside the section, the section is split there and only the later part
    moves. The original slide and your reason are recorded and shown in the notes."""
    return _lecture().set_section_slide(section_id, slide, reason, from_time)


@server.tool()
@traced
def revise_sentence(section_id: int, index: int, text: str, source: str | None = None) -> dict:
    """Replace one saved sentence (1-based index, optionally with a new source) and re-check the whole section.
    Same result as save_explanation."""
    return _lecture().revise_sentence(section_id, index, text, source)


@server.tool()
@traced
def export_notes() -> dict:
    """Write the study notes (explanations with their trail, and the untouched transcript) to study_notes.md."""
    return {"path": str(_lecture().export())}


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()
