"""End-to-end check of the MCP server through a real MCP client over stdio.

  python scripts/mcp_smoke_test.py --workdir DIR [--section 4]
Starts `python -m lsa.mcp_server`, lists tools, opens the lecture, reads a section, and saves an
explanation that contains one deliberately unsupported number to see the warning come back.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


def _content(res) -> dict | list | str:
    if getattr(res, "structured_content", None):
        sc = res.structured_content
        return sc.get("result", sc) if isinstance(sc, dict) else sc
    texts = [c.text for c in res.content if getattr(c, "type", "") == "text"]
    try:
        return json.loads(texts[0]) if len(texts) == 1 else [json.loads(t) for t in texts]
    except (json.JSONDecodeError, IndexError):
        return "\n".join(texts)


async def run(workdir: str, sid: int) -> None:
    params = StdioServerParameters(command=sys.executable, args=["-m", "lsa.mcp_server"])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            tools = await s.list_tools()
            print("tools:", [t.name for t in tools.tools])
            print("open_lecture:", _content(await s.call_tool("open_lecture", {"workdir": workdir})))
            sec = _content(await s.call_tool("get_section", {"section_id": sid}))
            print(f"get_section({sid}): {sec['time']} slide {sec['slide']} '{sec['title'][:50]}', transcript {len(sec['transcript'])} chars")
            print("search_slides:", [x["title"][:40] for x in _content(await s.call_tool("search_slides", {"query": "discriminative"}))])
            start, end = sec["start"], min(sec["end"], sec["start"] + 15)
            raw_words = sec["transcript"]
            sentence = {"text": "Discriminative models learn p(y|x) and were trained on 1000000 images.", "start": start, "end": end}
            res = _content(await s.call_tool("save_explanation", {"section_id": sid, "sentences": [sentence],
                                                                   "decisions": [], "notes": []}))
            print("save_explanation warnings:", res["warnings"])
            print("markdown:", res["markdown"][:200])
            print("export:", _content(await s.call_tool("export_notes", {})))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--section", type=int, default=4)
    a = ap.parse_args()
    asyncio.run(run(a.workdir, a.section))
