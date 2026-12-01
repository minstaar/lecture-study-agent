"""Sample evaluation clips from a real lecture recording and write the gold worksheet.

Follows docs/eval_protocol_real.md: the recording is split into N equal strata and one
~2 minute clip is drawn from each with a fixed seed. Clip edges snap to Clova Note
utterance boundaries so every condition is compared on exactly the same words.

Everything written here goes to a private folder that git ignores.

  python scripts/make_real_worksheet.py --audio "tests/lecture/x.m4a" --clova "tests/lecture/x.txt" \
      --slides data/private/cv/1119/slides_14.pdf data/private/cv/1119/slides_15.pdf \
      --out data/private/cv/1119
"""

from __future__ import annotations

import argparse
import json
import random
import wave
from pathlib import Path

import numpy as np

from lsa.audio import SAMPLE_RATE, load_audio
from lsa.clova import parse_clova
from lsa.slides import load_slides
from lsa.terms import hotword_list

SEED = 20261201


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def pick_clips(cues, total: float, n: int, min_len: float, seed: int) -> list[dict]:
    rng = random.Random(seed)
    clips = []
    width = total / n
    for k in range(n):
        lo, hi = k * width, (k + 1) * width - min_len
        t = rng.uniform(lo, max(lo, hi))
        start_i = next((i for i, c in enumerate(cues) if c.start >= t), len(cues) - 1)
        j = start_i
        while j + 1 < len(cues) and cues[j].end - cues[start_i].start < min_len:
            j += 1
        clips.append({"id": f"clip{k + 1}", "stratum": k + 1, "cue_first": start_i, "cue_last": j,
                      "start": cues[start_i].start, "end": cues[j].end})
    return clips


def write_wav(path: Path, audio: np.ndarray) -> None:
    pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm.tobytes())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--clova", required=True)
    ap.add_argument("--slides", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--min-len", type=float, default=110.0)
    args = ap.parse_args()

    out = Path(args.out)
    (out / "clips").mkdir(parents=True, exist_ok=True)
    (out / "gold").mkdir(parents=True, exist_ok=True)
    audio = load_audio(args.audio)
    total = len(audio) / SAMPLE_RATE
    cues = parse_clova(args.clova, total)
    clips = pick_clips(cues, total, args.n, args.min_len, SEED)
    slides = [s for pdf in args.slides for s in load_slides(pdf)]

    lines = ["# 정답 작업지 (비공개)", "",
             "규칙은 `docs/eval_protocol_real.md`의 '정답' 절을 따릅니다. 요약:",
             "- 클립 wav를 들으며 **실제로 말한 전문용어를 순서대로, 말한 횟수만큼** `gold/clipN.txt`에 한 줄씩 적습니다.",
             "- 철자는 슬라이드 표기를 따릅니다. 안 들리면 `?`를 붙입니다(예: `encoder?`). 메모는 `#` 뒤에 씁니다.",
             "- 아래 클로바노트 텍스트는 따라 듣기용입니다. 거기 적힌 철자를 그대로 믿지 마세요.",
             "- 이 작업이 끝나기 전에는 교정 결과를 보지 않습니다.", "",
             "철자 참고용 슬라이드 용어: " + ", ".join(hotword_list(slides, 80)), ""]
    for c in clips:
        seg = audio[int(c["start"] * SAMPLE_RATE):int(c["end"] * SAMPLE_RATE)]
        write_wav(out / "clips" / f"{c['id']}.wav", seg)
        text = "\n\n".join(f"[{mmss(x.start)}] {x.text}" for x in cues[c["cue_first"]:c["cue_last"] + 1])
        gold = out / "gold" / f"{c['id']}.txt"
        if not gold.exists():
            gold.write_text(f"# {c['id']}  원본 {mmss(c['start'])}–{mmss(c['end'])}\n"
                            "# 말한 순서대로 한 줄에 용어 하나. 예:\n# generative model\n# GAN  # 두 번째 언급\n", encoding="utf-8")
        lines += [f"## {c['id']} — 원본 녹음 {mmss(c['start'])}–{mmss(c['end'])} ({c['end'] - c['start']:.0f}초, 구간 {c['stratum']}/{args.n})", "",
                  f"- 들을 파일: `clips/{c['id']}.wav`", f"- 정답 파일: `gold/{c['id']}.txt`", "",
                  "<details><summary>클로바노트 텍스트 (따라 듣기용)</summary>", "", text, "", "</details>", ""]
    (out / "worksheet.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "clips.json").write_text(json.dumps({"seed": SEED, "total_seconds": total, "clips": clips}, indent=1),
                                    encoding="utf-8")
    for c in clips:
        print(f"{c['id']}: {mmss(c['start'])}-{mmss(c['end'])} ({c['end'] - c['start']:.0f}s)")


if __name__ == "__main__":
    main()
