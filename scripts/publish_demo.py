"""Copy the demo run (scripts/run_demo.sh) into docs/demo/ for publishing: the study notes, the tool-call trace and
the agent's own messages, with local paths removed and the name of a student called on in the lecture replaced.

  python scripts/publish_demo.py --workdir data/work/demo/lec01 --out docs/demo/ocw-6.0001-lec01
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# A student whose name the lecturer reads out (raffle winner): a private person, not part of the lecture content.
PRIVATE = [r"Lauren,? ?⟨?Zov\.?⟩?", r"Lauren", r"Zov", r"Z-O-V"]


def clean(text: str) -> str:
    for root in {str(ROOT), str(ROOT).replace("\\", "/")}:
        text = text.replace(root + "\\", "").replace(root + "/", "").replace(root, ".")
        text = text.replace(root.replace("\\", "\\\\") + "\\\\", "")  # inside JSON strings
    for pat in PRIVATE:
        text = re.sub(pat, "[수강생 이름]", text)
    return text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", default="data/work/demo/lec01")
    ap.add_argument("--out", default="docs/demo/ocw-6.0001-lec01")
    args = ap.parse_args()
    wd, out = Path(args.workdir), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "study_notes.md").write_text(clean((wd / "study_notes.md").read_text(encoding="utf-8")), encoding="utf-8")
    (out / "trace.jsonl").write_text(clean((wd / "trace.jsonl").read_text(encoding="utf-8")), encoding="utf-8")
    msgs = []
    for line in (wd / "agent.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if d.get("type") == "assistant":
            msgs += [c["text"] for c in d["message"]["content"] if c.get("type") == "text"]
        if d.get("type") == "result":
            run = {k: d.get(k) for k in ("num_turns", "duration_ms", "total_cost_usd")}
    body = ["# 에이전트가 쓴 메시지 (도구 호출 사이의 말과 마지막 보고)", "",
            f"턴 {run['num_turns']}번, {run['duration_ms'] / 60000:.1f}분, API 비용 환산 ${run['total_cost_usd']:.2f}", ""]
    for m in msgs:
        body += ["---", "", m, ""]
    (out / "agent_messages.md").write_text(clean("\n".join(body)), encoding="utf-8")
    left = [p.name for p in out.iterdir() if re.search(r"Lauren|Zov|Users\\\\User|Users/User|C:\\\\Users",
                                                         p.read_text(encoding="utf-8"))]
    print(f"wrote {out}; files still containing a private name or local path: {left or 'none'}")


if __name__ == "__main__":
    main()
