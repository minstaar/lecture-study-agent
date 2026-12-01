"""Run the pre-registered correction conditions on the private evaluation clips.

Conditions (docs/eval_protocol_real.md):
  clova            - Clova Note transcript as is
  clova+noslide    - local LLM correction, transcript only
  clova+aligned    - local LLM correction with the aligned slide and its neighbours
  clova+agent      - evidence-seeking agent (re-search slides / mark uncertain)
  whisper, whisper+hint - Whisper large-v3 without / with slide-term hints (Q3, no correction)

Outputs (private, git-ignored): <dir>/runs/<condition>.json with per-clip text, and
the agent's traces in <dir>/runs/agent_traces.json.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

from lsa.agent import SlideIndex, run_agent
from lsa.align import Chunk, align
from lsa.clova import parse_clova
from lsa.correct import correct
from lsa.slides import load_slides


def load_deck(pdfs: list[str]):
    """Concatenate decks with unique slide numbers (deck 2 continues after deck 1)."""
    out, offset = [], 0
    for pdf in pdfs:
        deck = load_slides(pdf)
        out += [replace(s, number=s.number + offset) for s in deck]
        offset += len(deck)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="private folder with clips.json, whisper_*.json")
    ap.add_argument("--clova", required=True)
    ap.add_argument("--slides", nargs="+", required=True)
    args = ap.parse_args()

    d = Path(args.dir)
    meta = json.loads((d / "clips.json").read_text(encoding="utf-8"))
    cues = parse_clova(args.clova, meta["total_seconds"])
    slides = load_deck(args.slides)
    by_num = {s.number: s for s in slides}
    index = SlideIndex(slides)
    alignment = align([Chunk(c.start, c.end, c.text) for c in cues], slides)

    runs = {k: {} for k in ["clova", "clova+noslide", "clova+aligned", "clova+agent", "whisper", "whisper+hint"]}
    traces, edits_log = {}, {}
    for clip in meta["clips"]:
        cid = clip["id"]
        parts = {k: [] for k in ["clova", "clova+noslide", "clova+aligned", "clova+agent"]}
        for i in range(clip["cue_first"], clip["cue_last"] + 1):
            text = cues[i].text
            k = alignment[i].slide
            ctx = [by_num[n] for n in (k - 1, k, k + 1) if n in by_num]
            c_none = correct(text, None)
            c_al = correct(text, ctx)
            ag = run_agent(text, ctx, index)
            parts["clova"].append(text)
            parts["clova+noslide"].append(c_none.text_out)
            parts["clova+aligned"].append(c_al.text_out)
            parts["clova+agent"].append(ag.text_out)
            traces[f"{cid}/cue{i}"] = {"aligned_slide": k, "candidates": alignment[i].candidates, **ag.to_dict()}
            edits_log[f"{cid}/cue{i}"] = {"noslide": [e.__dict__ for e in c_none.edits],
                                          "aligned": [e.__dict__ for e in c_al.edits],
                                          "agent": [e.__dict__ for e in ag.edits]}
            print(f"{cid} cue{i}: slide {k}  edits applied noslide={sum(e.applied for e in c_none.edits)} "
                  f"aligned={sum(e.applied for e in c_al.edits)} agent={sum(e.applied for e in ag.edits)} "
                  f"uncertain={len(ag.uncertain)}", flush=True)
        for key, texts in parts.items():
            runs[key][cid] = " ".join(texts)
        for key, fname in [("whisper", "whisper_large-v3.json"), ("whisper+hint", "whisper_large-v3__slides.json")]:
            segs = json.loads((d / fname).read_text(encoding="utf-8"))["segments"]
            runs[key][cid] = " ".join(s["text"] for s in segs if s["end"] > clip["start"] and s["start"] < clip["end"])

    out = d / "runs"
    out.mkdir(exist_ok=True)
    for key, texts in runs.items():
        (out / f"{key}.json").write_text(json.dumps(texts, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "agent_traces.json").write_text(json.dumps(traces, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "edits.json").write_text(json.dumps(edits_log, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
