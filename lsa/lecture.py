"""A prepared lecture: transcript (raw layer), slides, sections, and the explanations written so far.

  prepare(audio, slides, workdir)   Whisper transcription + slide alignment, cached in workdir (minutes, GPU)
  Lecture(workdir)                  open a prepared lecture; everything the MCP tools need

The raw layer is never changed. Explanations are stored separately with their trail (lsa.trail).
Flags in the raw layer come only from Whisper's own word confidence (< 0.5); no word lists.
"""

from __future__ import annotations

import json
import time
from dataclasses import replace
from pathlib import Path

from lsa.align import align, make_chunks
from lsa.review_agent import words_from_segments
from lsa.slides import load_slides
from lsa.trail import render

LOW_CONF = 0.5


def mmss(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def _deck(pdfs: list[str]):
    slides, offset = [], 0
    for pdf in pdfs:
        deck = load_slides(pdf)
        slides += [replace(s, number=s.number + offset) for s in deck]
        offset += len(deck)
    return slides


def prepare(audio: str, slides: list[str], workdir: str, model: str = "large-v3") -> dict:
    from lsa.audio import load_audio
    from lsa.stt import to_json, transcribe

    wd = Path(workdir)
    wd.mkdir(parents=True, exist_ok=True)
    tr = wd / "transcript.json"
    if not tr.exists():
        t0 = time.time()
        segs = transcribe(load_audio(audio), model=model)
        tr.write_text(json.dumps({"model": model, "seconds": round(time.time() - t0, 1), "segments": to_json(segs)},
                                 ensure_ascii=False), encoding="utf-8")
    segs = json.loads(tr.read_text(encoding="utf-8"))["segments"]
    deck = _deck(slides)
    sections = []
    for a in align(make_chunks(segs), deck):
        if sections and sections[-1]["slide"] == a.slide:
            sections[-1]["end"] = a.chunk.end
        else:
            sections.append({"slide": a.slide, "start": a.chunk.start, "end": a.chunk.end})
    by_num = {s.number: s for s in deck}
    for i, s in enumerate(sections):
        s["id"] = i + 1
        s["title"] = by_num[s["slide"]].title[:80]
    meta = {"audio": str(Path(audio).resolve()), "slides": [str(Path(p).resolve()) for p in slides],
            "duration": segs[-1]["end"] if segs else 0.0, "sections": sections}
    (wd / "lecture.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta


class Lecture:
    def __init__(self, workdir: str):
        self.wd = Path(workdir)
        self.meta = json.loads((self.wd / "lecture.json").read_text(encoding="utf-8"))
        segs = json.loads((self.wd / "transcript.json").read_text(encoding="utf-8"))["segments"]
        self.words = words_from_segments(segs)
        self.deck = _deck(self.meta["slides"])
        self.by_num = {s.number: s for s in self.deck}
        self._index = None
        self._listener = None
        self.heard: list[dict] = []  # re-listens done in this session: {start, end, text, confidence}
        notes = self.wd / "explanations.json"
        self.explanations = json.loads(notes.read_text(encoding="utf-8")) if notes.exists() else {}

    # --- reading -----------------------------------------------------------------------------------
    def sections(self) -> list[dict]:
        out = []
        for s in self.meta["sections"]:
            ws = self._words(s["start"], s["end"])
            out.append({**s, "time": f"{mmss(s['start'])}-{mmss(s['end'])}",
                        "low_confidence_words": sum(w.prob < LOW_CONF for w in ws),
                        "explained": str(s["id"]) in self.explanations})
        return out

    def _words(self, start: float, end: float):
        return [w for w in self.words if start <= w.start < end]

    def raw_text(self, start: float, end: float, every: float = 10.0) -> str:
        out, last = [], -1e9
        for w in self._words(start, end):
            if w.start - last >= every:
                out.append(f"[{mmss(w.start)}|{w.start:.1f}s]")
                last = w.start
            out.append(f"⟨{w.text}⟩" if w.prob < LOW_CONF else w.text)
        return " ".join(out)

    def section(self, sid: int) -> dict:
        s = next(x for x in self.meta["sections"] if x["id"] == sid)
        slide = self.by_num[s["slide"]]
        return {"id": sid, "slide": s["slide"], "title": slide.title, "start": s["start"], "end": s["end"],
                "time": f"{mmss(s['start'])}-{mmss(s['end'])}", "slide_text": slide.text,
                "transcript": self.raw_text(s["start"], s["end"])}

    def search_slides(self, query: str, k: int = 3) -> list[dict]:
        from lsa.agent import SlideIndex

        if self._index is None:
            self._index = SlideIndex(self.deck)
        return [{"slide": s.number, "title": s.title, "text": s.text[:1500]} for s in self._index.search(query, k)]

    def listen_again(self, start: float, end: float) -> dict:
        from lsa.audio import load_audio
        from lsa.review_agent import Listener

        if self._listener is None:
            # re-listen with the same Whisper model that made the transcript (prepare --model)
            model = json.loads((self.wd / "transcript.json").read_text(encoding="utf-8")).get("model", "large-v3")
            self._listener = Listener(load_audio(self.meta["audio"]), model=model)
        text, conf = self._listener.listen(start, end)  # pads ±3 s, no hints (hints made Whisper invent text)
        rec = {"start": round(start, 1), "end": round(end, 1), "text": text, "confidence": conf}
        self.heard.append(rec)
        return rec

    # --- writing -----------------------------------------------------------------------------------
    def save_explanation(self, sid: int, sentences: list[dict], decisions: list[dict], notes: list[str]) -> dict:
        """Store an explanation for a section and return its trail. Each sentence: {text, start, end} (seconds).
        Checks run on the whole section (lsa.trail.check_section); sentence times are for navigation only."""
        from lsa.trail import check_section

        sec = next(x for x in self.meta["sections"] if x["id"] == sid)
        raw = " ".join(w.text for w in self._words(sec["start"], sec["end"]))
        heard = " ".join(h["text"] for h in self.heard if h["end"] + 3 >= sec["start"] and h["start"] - 3 <= sec["end"])
        texts = [s["text"] for s in sentences]
        tr = check_section(texts, raw, heard, decisions)
        checked, warnings = [], []
        for i, (s, st) in enumerate(zip(sentences, tr["sentences"]), 1):
            trail = {**st, "decisions": tr["decisions"]}
            checked.append({"text": s["text"], "start": float(s.get("start", sec["start"])),
                            "end": float(s.get("end", sec["end"])), "trail": st, "markdown": render(s["text"], trail)})
            if st["unsupported"]:
                warnings.append(f"sentence {i}: not in this section's transcript or re-listens: {', '.join(st['unsupported'])} "
                                "(move to notes as an addition, declare as a decision, or remove)")
            if st["completes_cut_sentence"]:
                warnings.append(f"sentence {i}: the section's transcript stops mid-sentence, but your last sentence is finished; end it with …")
        for r in tr["rejected_decisions"]:
            warnings.append(f"decision {r.get('heard')!r} -> {r.get('decided')!r} rejected: {r['why']}")
        self.explanations[str(sid)] = {"section": sid, "sentences": checked, "decisions": decisions, "notes": notes,
                                       "changes": tr["changes"], "saved_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        (self.wd / "explanations.json").write_text(json.dumps(self.explanations, ensure_ascii=False, indent=1), encoding="utf-8")
        return {"section": sid, "warnings": warnings,
                "markdown": " ".join(c["markdown"] for c in checked) + "".join(f" [보충: {n}]" for n in notes if n.strip())}

    def export(self) -> Path:
        lines = ["# 학습 노트", "", f"- 녹음: `{Path(self.meta['audio']).name}`",
                 "- 표기: `{결정|원문: 들린 말}` 문맥으로 정한 말 · `⟪…⟫` 원문·다시 듣기에 없는 말 · `[보충: …]` 강의자가 하지 않은 설명", ""]
        for s in self.meta["sections"]:
            ex = self.explanations.get(str(s["id"]))
            if not ex:
                continue
            lines += [f"## [{mmss(s['start'])}–{mmss(s['end'])}] 슬라이드 {s['slide']}: {s['title']}", ""]
            for c in ex["sentences"]:
                lines.append(f"- `{mmss(c['start'])}` {c['markdown']}")
            for n in ex["notes"]:
                if n.strip():
                    lines.append(f"- [보충: {n}]")
            lines += ["", "<details><summary>원문 층 (Whisper, 수정 없음)</summary>", "",
                      self.raw_text(s["start"], s["end"]), "", "</details>", ""]
        out = self.wd / "study_notes.md"
        out.write_text("\n".join(lines), encoding="utf-8")
        return out
