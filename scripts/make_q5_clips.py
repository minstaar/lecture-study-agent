"""Sample the Q5 evaluation clips: parts of the lecture never used in Q1-Q4.

The lecture is split into 3 equal strata; in each, a ~2 minute window is drawn with a fixed seed,
at least 30 s away from every earlier clip, and snapped to Whisper segment boundaries.
Outputs (private): <dir>/q5/clips.json and <dir>/q5/clips/<id>.wav
"""

from __future__ import annotations

import argparse
import json
import random
import wave
from pathlib import Path

import numpy as np

from lsa.audio import SAMPLE_RATE, load_audio

SEED = 20261202


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--length", type=float, default=120.0)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--prefix", default="q5")
    ap.add_argument("--avoid", nargs="*", default=[], help="extra busy windows like 600-720 (seconds)")
    ap.add_argument("--avoid-clips", nargs="*", default=[], help="other clips.json files whose clips must be avoided")
    args = ap.parse_args()
    d = Path(args.dir)
    old = json.loads((d / "clips.json").read_text(encoding="utf-8"))
    segs = json.loads((d / "whisper_large-v3.json").read_text(encoding="utf-8"))["segments"]
    total = old["total_seconds"]
    busy = [(c["start"] - 30, c["end"] + 30) for c in old["clips"]]
    for w in args.avoid:
        a, b = map(float, w.split("-"))
        busy.append((a - 30, b + 30))
    for f in args.avoid_clips:
        busy += [(c["start"] - 30, c["end"] + 30) for c in json.loads(Path(f).read_text(encoding="utf-8"))["clips"]]
    rng = random.Random(args.seed)
    clips = []
    width = total / args.n
    for k in range(args.n):
        for _ in range(1000):
            t = rng.uniform(k * width, (k + 1) * width - args.length)
            s0 = next((s for s in segs if s["start"] >= t), None)
            if s0 is None:
                continue
            start = s0["start"]
            end = next((s["end"] for s in segs if s["end"] >= start + args.length), segs[-1]["end"])
            if all(end < b0 or start > b1 for b0, b1 in busy):
                clips.append({"id": f"{args.prefix}_{k + 1}", "start": start, "end": end})
                busy.append((start - 30, end + 30))
                break
    out = d / args.prefix
    (out / "clips").mkdir(parents=True, exist_ok=True)
    audio = load_audio(args.audio)
    for c in clips:
        seg = audio[int(c["start"] * SAMPLE_RATE):int(c["end"] * SAMPLE_RATE)]
        pcm = (np.clip(seg, -1, 1) * 32767).astype(np.int16)
        with wave.open(str(out / "clips" / f"{c['id']}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SAMPLE_RATE)
            w.writeframes(pcm.tobytes())
    (out / "clips.json").write_text(json.dumps({"seed": args.seed, "clips": clips}, indent=1), encoding="utf-8")
    for c in clips:
        print(f"{c['id']}: {int(c['start'] // 60):02d}:{int(c['start'] % 60):02d}-{int(c['end'] // 60):02d}:{int(c['end'] % 60):02d}")


if __name__ == "__main__":
    main()
