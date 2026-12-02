"""Blind review sheet for the corrections on the private clips, ordered for a 30-minute session.

Every distinct edit (original -> corrected) is listed once, without saying which condition
made it, with a short audio file of that utterance so the reviewer can listen and judge:
  맞게 고침 (O) / 잘못 바꿈 (X) / 판단 어려움 (?)

Order (most useful first):
  A. edits where the one-shot corrector and the agent disagree (one applied it, the other did not)
  B. edits the guard refused although they introduce a new word (possible correct fixes the guard blocked)
  C. all other applied edits

Writes (private): <dir>/review/review_blind.md, <dir>/review/audio/itemN.wav, <dir>/review/key.json
"""

from __future__ import annotations

import argparse
import json
import random
import re
import wave
from pathlib import Path

import numpy as np

from lsa.audio import SAMPLE_RATE, load_audio
from lsa.clova import parse_clova

REFUSALS_TO_SKIP = ("no change", "original not found", "only fillers", "only deletes")


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def write_wav(path: Path, audio: np.ndarray) -> None:
    pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm.tobytes())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--clova", required=True)
    args = ap.parse_args()
    d = Path(args.dir)
    meta = json.loads((d / "clips.json").read_text(encoding="utf-8"))
    cues = parse_clova(args.clova, meta["total_seconds"])
    edits = json.loads((d / "runs" / "edits.json").read_text(encoding="utf-8"))

    items: dict[tuple, dict] = {}
    for where, conds in edits.items():
        for cond, lst in conds.items():
            for e in lst:
                key = (where, e["original"], e["corrected"])
                it = items.setdefault(key, {"applied_by": set(), "refused_by": {}})
                if e["applied"]:
                    it["applied_by"].add(cond)
                elif e.get("rejected") and not e["rejected"].startswith(REFUSALS_TO_SKIP):
                    it["refused_by"][cond] = e["rejected"]

    groups = {"A": [], "B": [], "C": []}
    for key, it in items.items():
        a, r = it["applied_by"], it["refused_by"]
        if a and ("aligned" in a) != ("agent" in a):
            groups["A"].append((key, it))
        elif not a and r:
            groups["B"].append((key, it))
        elif a:
            groups["C"].append((key, it))
    rng = random.Random(11)
    for g in groups.values():
        rng.shuffle(g)

    out = d / "review"
    (out / "audio").mkdir(parents=True, exist_ok=True)
    audio = load_audio(args.audio)
    titles = {"A": "A. 우선 확인 — 두 교정 방식의 결과가 갈린 수정",
              "B": "B. 우선 확인 — 안전장치가 막은 수정 (맞는 교정이었는지)",
              "C": "C. 시간이 되면 — 나머지 적용된 수정"}
    lines = ["# 블라인드 검수표 (비공개)", "",
             "각 줄의 음성 파일(`audio/itemN.wav`, 발화 하나 약 30~40초)을 듣고, **바뀐 것** 칸이 실제로 들린 말과 맞는지 판정해 주세요.",
             "어느 교정 방식이 만든 수정인지는 일부러 숨겼습니다.", "",
             "판정: `O` 맞게 고침 · `X` 잘못 바꿈 · `?` 판단 어려움. 메모는 선택입니다.", ""]
    key_map, n = {}, 0
    for g in "ABC":
        if not groups[g]:
            continue
        lines += [f"## {titles[g]} ({len(groups[g])}건)", "",
                  "| # | 음성 | 원본 녹음 시각 | 원래 전사 | 바뀐 것 | 판정 | 메모 |", "|---|---|---|---|---|---|---|"]
        for (where, orig, corr), it in groups[g]:
            n += 1
            cue_i = int(re.search(r"cue(\d+)", where).group(1))
            cue = cues[cue_i]
            seg = audio[int(max(cue.start - 1, 0) * SAMPLE_RATE):int((cue.end + 1) * SAMPLE_RATE)]
            write_wav(out / "audio" / f"item{n}.wav", seg)
            o = orig.replace("|", "/")[:60]
            c = corr.replace("|", "/")[:60]
            lines.append(f"| {n} | `audio/item{n}.wav` | {mmss(cue.start)} | {o} | {c} |  |  |")
            key_map[n] = {"group": g, "where": where, "original": orig, "corrected": corr,
                          "applied_by": sorted(it["applied_by"]), "refused_by": it["refused_by"]}
        lines.append("")
    (out / "review_blind.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key_map, ensure_ascii=False, indent=1), encoding="utf-8")
    print({g: len(v) for g, v in groups.items()}, "items:", n)


if __name__ == "__main__":
    main()
