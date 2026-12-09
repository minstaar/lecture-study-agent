"""Score the demo agent's slide fixes on the public OCW lecture against the gold labels in data/gold:
before (automatic alignment) vs after (agent), on 20 s chunks of the time range the agent worked on.

The gold labels are Claude's draft from captions and slide text, checked against the video only where a slide
is on screen (scripts/visual_check.py). The script also scores the chunks that contain such a frame, using
data/work/ocw-6.0001/<lecture>/visual_obs.json when it exists.

  python scripts/score_demo_alignment.py --workdir data/work/demo/lec01 --lecture lec01 --from 318 --to 1307
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scipy.stats import binomtest

from lsa.align import make_chunks
from lsa.gold import load, slide_at
from lsa.vtt import parse_vtt

ROOT = Path(__file__).resolve().parents[1]


def section_slide(sections: list[dict], t: float, key: str) -> int:
    prev = [s for s in sections if s["start"] <= t] or sections[:1]
    s = prev[-1]
    return s.get(key, s["slide"]) if key == "auto_slide" else s["slide"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", default="data/work/demo/lec01")
    ap.add_argument("--lecture", default="lec01")
    ap.add_argument("--from", dest="lo", type=float, default=318)
    ap.add_argument("--to", dest="hi", type=float, default=1307)
    args = ap.parse_args()
    wd = Path(args.workdir)
    meta = json.loads((wd / "lecture.json").read_text(encoding="utf-8"))
    stt = json.loads((wd / "transcript.json").read_text(encoding="utf-8"))["segments"]
    segs = load(ROOT / "data/gold/ocw-6.0001" / args.lecture / "alignment.json",
                parse_vtt(ROOT / "data/raw/ocw-6.0001" / args.lecture / "captions.vtt"))
    secs = sorted(meta["sections"], key=lambda s: s["start"])
    n = b_ok = a_ok = fixed = broke = 0
    rows = []
    for c in make_chunks(stt):
        t = (c.start + c.end) / 2
        gold = slide_at(segs, t)
        if not (args.lo <= t < args.hi) or not gold:
            continue
        b, a = section_slide(secs, t, "auto_slide"), section_slide(secs, t, "slide")
        n += 1
        b_ok += b in gold
        a_ok += a in gold
        fixed += a in gold and b not in gold
        broke += b in gold and a not in gold
        rows.append({"start": c.start, "end": c.end, "b": b in gold, "a": a in gold})
    p = binomtest(fixed, fixed + broke).pvalue if fixed + broke else 1.0
    print(f"{n} chunks: automatic {b_ok}/{n} = {b_ok / n:.1%}, after the agent {a_ok}/{n} = {a_ok / n:.1%}; "
          f"fixed {fixed}, broke {broke} (McNemar exact p = {p:.3g})")
    obs_file = ROOT / "data/work/ocw-6.0001" / args.lecture / "visual_obs.json"
    if obs_file.exists():
        frames = [o["time"] for o in json.loads(obs_file.read_text(encoding="utf-8")) if o.get("slide")]
        v = [r for r in rows if any(r["start"] <= t <= r["end"] for t in frames)]
        vb, va = sum(r["b"] for r in v), sum(r["a"] for r in v)
        vf, vk = sum(r["a"] and not r["b"] for r in v), sum(r["b"] and not r["a"] for r in v)
        print(f"  of which {len(v)} chunks show a slide on screen (label checked against the video): "
              f"automatic {vb}/{len(v)}, after the agent {va}/{len(v)}; fixed {vf}, broke {vk}")


if __name__ == "__main__":
    main()
