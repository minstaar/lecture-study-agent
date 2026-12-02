"""Blind review sheet for a person who attended the lecture: slide alignment and agent-written notes.

Part A  alignment: every 30 s chunk where the gold (made by Claude) and the agent-corrected alignment disagree,
        plus a random sample where they agree. The two candidate slides are shown as 1/2 in random order, so
        the reviewer does not know which came from whom; agreed chunks show one candidate.
Part B  Korean notes written by the agent through the MCP tools: each sentence with its source quote and the
        decisions it declared; the reviewer listens and marks O (lecturer said this), X (not said / wrong), ? .
Part C  (optional) the same for one English section.

Writes (private): <out>/review.md, <out>/key.json, <out>/audio/*.wav
"""

from __future__ import annotations

import argparse
import json
import random
import wave
from pathlib import Path

import numpy as np

from lsa.audio import SAMPLE_RATE, load_audio
from lsa.lecture import Lecture, mmss


def write_wav(path: Path, audio: np.ndarray, start: float, end: float) -> None:
    a = audio[int(max(start, 0) * SAMPLE_RATE):int(end * SAMPLE_RATE)]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def slide_at(meta: dict, t: float) -> int:
    prev = [s for s in meta["sections"] if s["start"] <= t]
    return prev[-1]["slide"] if prev else meta["sections"][0]["slide"]


def _ranges(lec: Lecture) -> list[tuple[int, int, str]]:
    from lsa.slides import load_slides

    out, start = [], 1
    for pdf in lec.meta["slides"]:
        n = len(load_slides(pdf))
        out.append((start, start + n - 1, pdf))
        start += n
    return out


def notes_part(lines, key, part, lec: Lecture, audio, sids, out: Path) -> None:
    for sid in sids:
        ex = lec.explanations[str(sid)]
        sec = next(s for s in lec.meta["sections"] if s["id"] == sid)
        name = f"{part}_section{sid}.wav"
        write_wav(out / "audio" / name, audio, sec["start"] - 1, sec["end"] + 1)
        lines += [f"### 구간 {sid} [{mmss(sec['start'])}–{mmss(sec['end'])}] 슬라이드 {sec['slide']}: {sec['title']}",
                  f"음성: `audio/{name}`", ""]
        decs = {d.get("decided"): d.get("heard") for d in ex["decisions"]}
        for i, c in enumerate(ex["sentences"], 1):
            item = f"{part}{sid}.{i}"
            key[item] = {"section": sid, "sentence": i}
            lines += [f"**[{item}]** `{mmss(c['start'])}` {c['text']}", f"- 근거(원문 층): “{c.get('source', '')}”"]
            used = [f"{k} ← 들린 말 “{v}”" for k, v in decs.items() if k and k in c["text"]]
            if used:
                lines.append("- 문맥으로 정한 말: " + "; ".join(used))
            lines += ["- 판정: ", ""]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ko", default="data/private/ai/1015")
    ap.add_argument("--en", default="data/private/cv/1119/workspace_retest")
    ap.add_argument("--out", default="data/private/review")
    ap.add_argument("--agree-sample", type=int, default=11)
    args = ap.parse_args()
    out = Path(args.out)
    (out / "audio").mkdir(parents=True, exist_ok=True)
    ko = Path(args.ko)
    gold = json.loads((ko / "gold_alignment.json").read_text(encoding="utf-8"))["chunks"]
    after = json.loads((ko / "workspace_test" / "lecture.json").read_text(encoding="utf-8"))
    lec = Lecture(str(ko / "workspace_test"))
    audio = load_audio(lec.meta["audio"])
    rng = random.Random(20261202)

    disagree, agree = [], []
    for g in gold:
        if not g["slides"]:
            continue
        a = slide_at(after, (g["start"] + g["end"]) / 2)
        (agree if a in g["slides"] else disagree).append((g, a))
    items = disagree + rng.sample(agree, min(args.agree_sample, len(agree)))
    rng.shuffle(items)

    key: dict = {}
    lines = ["# 사람 검수지 (비공개)", "",
             "강의를 들은 사람의 판정으로, Claude가 만든 정답과 에이전트의 결과를 확인합니다. 각 `판정:` 뒤에 적어 주세요.", "",
             "슬라이드 번호는 강의자료 PDF를 이어 붙인 번호입니다: "
             + ", ".join(f"{a}–{b}번 = `{Path(p).name}` {1}–{b - a + 1}쪽" for a, b, p in _ranges(lec)), "",
             "## A. 슬라이드 정렬 (기초인공지능 10/15)", "",
             "30초 구간마다 그때 화면에 있던 슬라이드를 고릅니다. 후보 번호(1/2)나 다른 슬라이드 번호, 모르면 `?`.",
             "후보가 하나뿐인 문항은 맞으면 `1`. 후보 순서는 무작위이고 누가 낸 답인지는 숨겼습니다.", ""]
    for k, (g, a) in enumerate(items, 1):
        item = f"A{k}"
        cands = sorted(set(g["slides"]) | {a})
        rng.shuffle(cands)
        name = f"{item}.wav"
        write_wav(out / "audio" / name, audio, g["start"] - 2, g["end"] + 2)
        key[item] = {"start": g["start"], "end": g["end"], "gold": g["slides"], "agent": a, "candidates": cands}
        text = " ".join(w.text for w in lec._words(g["start"], g["end"]))
        lines += [f"**[{item}]** {mmss(g['start'])}–{mmss(g['end'])}  음성: `audio/{name}`",
                  f"- 전사: {text}",
                  "- 후보: " + " / ".join(f"{i + 1}) 슬라이드 {c}: {lec.by_num[c].title}" for i, c in enumerate(cands)),
                  "- 판정: ", ""]

    lines += ["## B. 한국어 노트 (에이전트가 MCP 도구로 작성)", "",
              "음성을 들으며 문장마다 `O` (강의자가 한 말을 바르게 옮김), `X` (하지 않은 말이거나 틀림), `?` (판단 불가).",
              "`X`면 짧게 이유를 적어 주세요. 말을 다듬거나 순서를 바꾼 것은 `O`입니다. 문맥으로 정한 말이 틀렸으면 그것도 `X`.", ""]
    notes_part(lines, key, "B", lec, audio, [3, 4, 39], out)

    en = Lecture(args.en)
    lines += ["## C. (선택) 영어 노트 (컴퓨터비전 11/19)", "", "B와 같은 방식입니다.", ""]
    notes_part(lines, key, "C", en, load_audio(en.meta["audio"]), [6], out)

    (out / "review.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(items)} alignment items ({len(disagree)} disagreements), "
          f"{sum(1 for k in key if k[0] == 'B')} Korean sentences, {sum(1 for k in key if k[0] == 'C')} English -> {out}")


if __name__ == "__main__":
    main()
