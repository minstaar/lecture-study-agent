"""Compare demo runs by different agents on the same workspace start (scripts/run_demo.sh, run_demo_codex.sh):
slide alignment against the video-checked gold, and what each agent did according to the server's trace.

  python scripts/compare_demo_runs.py Claude=data/work/demo/lec01 Codex=data/work/demo/lec01_codex
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def other_tools(wd: Path) -> Counter:
    """Tools the agent used besides the lecture-study server, from its own log (Claude stream-json or Codex --json).
    A run that looked things up elsewhere (the first Codex run read MIT's official transcript through its built-in
    web search) is not comparable: the gold labels were made from that transcript."""
    out = Counter()
    for line in (wd / "agent.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if d.get("type") == "assistant":  # Claude
            for c in d["message"]["content"]:
                if c.get("type") == "tool_use" and "lecture-study" not in c["name"]:
                    out[c["name"]] += 1
        it = d.get("item") or {}
        if d.get("type") == "item.completed" and it.get("type") not in ("agent_message", "reasoning"):  # Codex
            if not (it.get("type") == "mcp_tool_call" and it.get("server") in ("lecture_study", "lecture-study")):
                out[f"{it.get('type')}:{it.get('server') or ''}:{it.get('tool') or ''}"] += 1
    return out


def source_coverage(wd: Path) -> float:
    """Share of the explained sections' transcript that some sentence quotes as its source (a long enough quote found
    with the same fuzzy rule as the checker). A proxy for "do not summarise away steps": it does not say whether
    the sentences are right, only how much of what was said they claim to cover."""
    from rapidfuzz import fuzz

    from lsa.lecture import Lecture
    from lsa.trail import _flat

    lec = Lecture(str(wd))
    tot = cov = 0
    for sid, ex in lec.explanations.items():
        s = next(x for x in lec.meta["sections"] if x["id"] == int(sid))
        raw = _flat(" ".join(w.text for w in lec._words(s["start"], s["end"])))
        mark = [False] * len(raw)
        for c in ex["sentences"]:
            q = _flat(c.get("source") or "")
            al = fuzz.partial_ratio_alignment(q, raw) if len(q) >= 8 else None
            if al and al.score >= 85:
                mark[al.dest_start:al.dest_end] = [True] * (al.dest_end - al.dest_start)
        tot, cov = tot + len(raw), cov + sum(mark)
    return cov / tot if tot else 0.0


def run_stats(wd: Path) -> dict:
    trace = [json.loads(l) for l in (wd / "trace.jsonl").read_text(encoding="utf-8").splitlines()]
    calls = Counter(r["tool"] for r in trace)
    saves = [r for r in trace if r["tool"] in ("save_explanation", "revise_sentence")]
    first_warn = {}
    last_warn = {}
    for r in saves:
        sid = r["args"].get("section_id")
        w = (r.get("result") or {}).get("warnings", [])
        first_warn.setdefault(sid, len(w))
        last_warn[sid] = len(w)
    ex = json.loads((wd / "explanations.json").read_text(encoding="utf-8")) if (wd / "explanations.json").exists() else {}
    sentences = [c for e in ex.values() for c in e["sentences"]]
    score = subprocess.run([sys.executable, str(ROOT / "scripts/score_demo_alignment.py"), "--workdir", str(wd)],
                           capture_output=True, text=True, encoding="utf-8").stdout.strip()
    return {
        "alignment": score,
        "tool calls": len(trace),
        "calls by tool": dict(calls),
        "errors": sum(1 for r in trace if r.get("error")),
        "other tools used": dict(other_tools(wd)) or "none",
        "sections explained": len(ex),
        "sentences": len(sentences),
        "decisions": sum(len(e["decisions"]) for e in ex.values()),
        "notes [보충]": sum(len([n for n in e["notes"] if n.strip()]) for e in ex.values()),
        "sentences without source": sum(1 for c in sentences if not (c.get("source") or "").strip()),
        "transcript covered by sources": f"{source_coverage(wd):.0%}",
        "mean sentence length (chars)": round(sum(len(c["text"]) for c in sentences) / max(len(sentences), 1)),
        "warnings at first save": sum(first_warn.values()),
        "warnings left": sum(last_warn.values()),
        "minutes": round((trace[-1]["t"] - trace[0]["t"]) / 60, 1) if trace else 0,
    }


def main() -> None:
    for arg in sys.argv[1:]:
        name, wd = arg.split("=", 1)
        print(f"== {name} ({wd})")
        for k, v in run_stats(Path(wd)).items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
