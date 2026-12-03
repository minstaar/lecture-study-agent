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


def prepare(audio: str, slides: list[str], workdir: str, model: str = "large-v3", language: str | None = "en") -> dict:
    from lsa.audio import load_audio
    from lsa.stt import repair_loops, to_json, transcribe

    wd = Path(workdir)
    wd.mkdir(parents=True, exist_ok=True)
    tr = wd / "transcript.json"
    if not tr.exists():
        t0 = time.time()
        pcm = load_audio(audio)
        segs, repairs = repair_loops(pcm, transcribe(pcm, model=model, language=language), model, language)
        tr.write_text(json.dumps({"model": model, "language": language, "seconds": round(time.time() - t0, 1),
                                  "loop_repairs": repairs, "segments": to_json(segs)},
                                 ensure_ascii=False), encoding="utf-8")
    info = json.loads(tr.read_text(encoding="utf-8"))
    segs = info["segments"]
    deck = _deck(slides)
    sections = []
    for a in align(make_chunks(segs), deck, language=info.get("language", "en")):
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
        self.info = json.loads((self.wd / "transcript.json").read_text(encoding="utf-8"))
        self.language = self.info.get("language", "en")
        segs = self.info["segments"]
        self.words = words_from_segments(segs)
        # index of the first word of every Whisper segment (segments start about where sentences start)
        self.seg_first, k = set(), 0
        for sg in segs:
            n = sum(1 for w in sg.get("words", []) if w["word"].strip())
            if n:
                self.seg_first.add(k)
            k += n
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

    def raw_text(self, start: float, end: float, every: float = 8.0) -> str:
        """Time marks at the start of Whisper segments (about where sentences start), at least `every` seconds
        apart, so a sentence's time can be read off the transcript."""
        out, last = [], -1e9
        for w in self._words(start, end):
            if not out or (w.i in self.seg_first and w.start - last >= every):
                out.append(f"[{mmss(w.start)}|{w.start:.1f}s]")
                last = w.start
            out.append(f"⟨{w.text}⟩" if w.prob < LOW_CONF else w.text)
        return " ".join(out)

    def section(self, sid: int) -> dict:
        s = next(x for x in self.meta["sections"] if x["id"] == sid)
        slide = self.by_num[s["slide"]]
        return {"id": sid, "slide": s["slide"], "title": slide.title, "start": s["start"], "end": s["end"],
                "time": f"{mmss(s['start'])}-{mmss(s['end'])}", "slide_text": slide.text,
                "transcript": self.raw_text(s["start"], s["end"]), "no_transcript": self.gaps(s["start"], s["end"])}

    def gaps(self, start: float, end: float, min_len: float = 30.0) -> list[str]:
        """Stretches of min_len+ seconds with no transcribed word. Voice detection drops quiet, distant speech
        (the first minutes of the Korean test lecture: a re-listen without it heard the lecture), so these are
        places to listen_again, not necessarily silence."""
        times = [start] + [w.start for w in self._words(start, end)] + [end]
        return [f"{mmss(a)}-{mmss(b)} ({a:.0f}-{b:.0f}s)" for a, b in zip(times, times[1:]) if b - a >= min_len]

    def search_slides(self, query: str, k: int = 3) -> list[dict]:
        from lsa.agent import SlideIndex

        if self._index is None:
            self._index = SlideIndex(self.deck, self.language)
        return [{"slide": s.number, "title": s.title, "text": s.text[:1500]} for s in self._index.search(query, k)]

    def listen_again(self, start: float, end: float) -> dict:
        from lsa.audio import load_audio
        from lsa.review_agent import Listener

        if self._listener is None:
            # re-listen with the same Whisper model that made the transcript (prepare --model)
            self._listener = Listener(load_audio(self.meta["audio"]), model=self.info.get("model", "large-v3"),
                                      language=self.language)
        text, conf = self._listener.listen(start, end)  # pads ±3 s, no hints (hints made Whisper invent text)
        rec = {"start": round(start, 1), "end": round(end, 1), "text": text, "confidence": conf}
        self.heard.append(rec)
        return rec

    # --- writing -----------------------------------------------------------------------------------
    def save_explanation(self, sid: int, sentences: list[dict], decisions: list[dict], notes: list[str]) -> dict:
        """Store an explanation for a section and return its trail. Each sentence: {text, source, start, end}:
        source = the transcript words the sentence explains, copied. Checks run on the whole section
        (lsa.trail.check_section); sentence times are for navigation only."""
        from lsa.trail import check_section

        sec = next(x for x in self.meta["sections"] if x["id"] == sid)
        raw = " ".join(w.text for w in self._words(sec["start"], sec["end"]))
        heard = " ".join(h["text"] for h in self.heard if h["end"] + 3 >= sec["start"] and h["start"] - 3 <= sec["end"])
        texts = [s["text"] for s in sentences]
        tr = check_section(texts, raw, heard, decisions, [s.get("source") for s in sentences], self.language)
        checked, warnings = [], []
        for i, (s, st) in enumerate(zip(sentences, tr["sentences"]), 1):
            trail = {**st, "decisions": [d for d in tr["decisions"] if d["sentence"] == i]}
            checked.append({"text": s["text"], "source": s.get("source", ""), "start": float(s.get("start", sec["start"])),
                            "end": float(s.get("end", sec["end"])), "trail": st, "markdown": render(s["text"], trail)})
            if st["unsupported"]:
                warnings.append(f"sentence {i}: not in this section's transcript or re-listens: {', '.join(st['unsupported'])} "
                                "(move to notes as an addition, declare as a decision, or remove)")
            if st["source_status"] == "missing":
                warnings.append(f"sentence {i}: no source; add the transcript words it explains, copied")
            elif st["source_status"] == "too short":
                warnings.append(f"sentence {i}: source too short to locate; quote a few more words")
            elif st["source_status"] == "not found":
                warnings.append(f"sentence {i}: source not found in this section's transcript or re-listens; copy it exactly")
            if st["completes_cut_sentence"]:
                warnings.append(f"sentence {i}: the section's transcript stops mid-sentence, but your last sentence is finished; end it with …")
        for d in tr["decisions"]:
            if d["sentence"] is None:
                warnings.append(f"decision {d['heard']!r} -> {d['decided']!r}: no sentence contains {d['decided']!r} "
                                "exactly, so the mark cannot be shown; make `decided` the words as written in the sentence")
        for r in tr["rejected_decisions"]:
            warnings.append(f"decision {r.get('heard')!r} -> {r.get('decided')!r} rejected: {r['why']}")
        self.explanations[str(sid)] = {"section": sid, "sentences": checked, "decisions": decisions, "notes": notes,
                                       "changes": tr["changes"], "saved_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        (self.wd / "explanations.json").write_text(json.dumps(self.explanations, ensure_ascii=False, indent=1), encoding="utf-8")
        return {"section": sid, "warnings": warnings,
                "markdown": " ".join(c["markdown"] for c in checked) + "".join(f" [보충: {n}]" for n in notes if n.strip())}

    def set_section_slide(self, sid: int, slide: int, reason: str, from_time: float | None = None) -> dict:
        """Correct the slide of a section (the automatic alignment can be wrong, especially across languages).
        With from_time inside the section, the section is split there and only the later part gets the slide.
        Every change is kept in lecture.json["slide_changes"] with the original slide and the reason."""
        if slide not in self.by_num:
            raise ValueError(f"no slide {slide} (deck has {len(self.deck)})")
        if not reason.strip():
            raise ValueError("give the reason (what in the transcript matches the slide)")
        secs = self.meta["sections"]
        sec = next(x for x in secs if x["id"] == sid)
        target = sec
        if from_time is not None and sec["start"] < from_time < sec["end"]:
            target = {"id": max(x["id"] for x in secs) + 1, "slide": sec["slide"], "start": float(from_time),
                      "end": sec["end"], "title": sec["title"]}
            sec["end"] = float(from_time)
            secs.append(target)
            secs.sort(key=lambda x: x["start"])
        # the slide the automatic alignment gave, kept through later changes and splits (the first test showed
        # "원래 28" for a split part whose automatic slide was 29, because 28 was the agent's own earlier change)
        target.setdefault("auto_slide", sec.get("auto_slide", sec["slide"]) if target is not sec else sec["slide"])
        change = {"section": target["id"], "from": target["slide"], "auto_slide": target["auto_slide"], "to": slide,
                  "reason": reason.strip(),
                  "split_from": sid if target is not sec else None, "at": time.strftime("%Y-%m-%d %H:%M:%S")}
        target["slide"], target["title"] = slide, self.by_num[slide].title[:80]
        target["slide_set_by"] = "agent"
        self.meta.setdefault("slide_changes", []).append(change)
        (self.wd / "lecture.json").write_text(json.dumps(self.meta, ensure_ascii=False, indent=1), encoding="utf-8")
        out = {"section": self.section(target["id"]), "change": change}
        if str(sid) in self.explanations and target is not sec:
            out["warning"] = f"section {sid} has a saved explanation covering the old range; save it again"
        return out

    def revise_sentence(self, sid: int, index: int, text: str, source: str | None = None) -> dict:
        """Replace one saved sentence (1-based index) and re-check the section."""
        ex = self.explanations[str(sid)]
        sents = [{k: c[k] for k in ("text", "source", "start", "end") if k in c} for c in ex["sentences"]]
        sents[index - 1]["text"] = text
        if source is not None:
            sents[index - 1]["source"] = source
        return self.save_explanation(sid, sents, ex["decisions"], ex["notes"])

    def export(self) -> Path:
        lines = ["# 학습 노트", "", f"- 녹음: `{Path(self.meta['audio']).name}`",
                 "- 표기: `{결정|원문: 들린 말}` 문맥으로 정한 말 · `⟪…⟫` 원문·다시 듣기에 없는 말 · `[보충: …]` 강의자가 하지 않은 설명", ""]
        for s in self.meta["sections"]:
            ex = self.explanations.get(str(s["id"]))
            if not ex:
                continue
            fixed = [c for c in self.meta.get("slide_changes", []) if c["section"] == s["id"]]
            auto = s.get("auto_slide", fixed[0]["from"]) if fixed else s["slide"]
            # Only when the slide differs from the automatic one: a split-off part that kept its slide is not a
            # correction (the demo run showed one headed "자동 정렬은 9" on slide 9, with the other part's reason).
            # Every change, splits included, is listed in the record at the end.
            why = next((c["reason"] for c in reversed(fixed) if c.get("to") == s["slide"]), fixed[-1]["reason"] if fixed else "")
            note = f" (슬라이드 정렬 수정: 자동 정렬은 {auto}, 이유: {why})" if s["slide"] != auto else ""
            lines += [f"## [{mmss(s['start'])}–{mmss(s['end'])}] 슬라이드 {s['slide']}: {s['title']}{note}", ""]
            for c in ex["sentences"]:
                lines.append(f"- `{mmss(c['start'])}` {c['markdown']}")
                if c.get("source"):
                    lines.append(f"  - 근거: “{c['source']}”")
            for n in ex["notes"]:
                if n.strip():
                    lines.append(f"- [보충: {n}]")
            lines += ["", "<details><summary>원문 층 (Whisper, 수정 없음)</summary>", "",
                      self.raw_text(s["start"], s["end"]), "", "</details>", ""]
        changes = self.meta.get("slide_changes", [])
        if changes:
            # every alignment fix, including sections that have no explanation (the first test's notes hid them)
            lines += ["## 슬라이드 정렬 수정 기록", "", "| 구간 | 자동 정렬 | 바뀜 | 이유 |", "|---|---|---|---|"]
            by_id = {x["id"]: x for x in self.meta["sections"]}
            for c in changes:
                sec = by_id.get(c["section"], {})
                when = f"{mmss(sec['start'])}–{mmss(sec['end'])}" if sec else str(c["section"])
                lines.append(f"| {when} | {c.get('auto_slide', c['from'])} | {c['from']} → {c['to']} | {c['reason']} |")
            lines.append("")
        out = self.wd / "study_notes.md"
        out.write_text("\n".join(lines), encoding="utf-8")
        return out
