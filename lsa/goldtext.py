"""Read a person-verified verbatim gold transcript.

Markup the annotator uses:
  # ...        comment line (ignored)
  ⟦word⟧       term mark left from a draft (the word counts as written)
  [?] or ?     could not be heard: left out of scoring
  {word}       decided from context (lecture content, notation), not from the sound alone.
               Left out of the primary score; included in the sensitivity analysis.
"""

from __future__ import annotations

import re
from pathlib import Path


def read_verbatim(path: str | Path, context: bool = False) -> str:
    body = "\n".join(ln for ln in Path(path).read_text(encoding="utf-8").splitlines()
                     if not ln.lstrip().startswith("#"))
    body = body.replace("⟦", " ").replace("⟧", " ")
    body = re.sub(r"\{([^{}]*)\}", (r" \1 " if context else " "), body)
    body = re.sub(r"\S*\[\?\]\S*|(?<!\S)\?(?!\S)|____", " ", body)
    return body
