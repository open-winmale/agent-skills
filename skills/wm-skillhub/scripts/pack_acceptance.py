"""Pack acceptance helpers for update-from-catalog.sh."""

from __future__ import annotations

import re

_MD_LINK = re.compile(r"\]\(references/")
_TICK_REF = re.compile(r"`references/[^`]*`")
_OTHER_SKILL = re.compile(r"`(?:wm|role)-[a-z0-9-]+`")


def _line_at(text: str, index: int) -> str:
    start = text.rfind("\n", 0, index) + 1
    end = text.find("\n", index)
    if end < 0:
        end = len(text)
    return text[start:end]


def needs_local_refs(text: str) -> bool:
    """True when SKILL.md points at this pack's own references/ files.

    A markdown link ](references/ always counts. A backtick path counts only
    when the same line does not name another skill: routing tables often say
    "read `references/index.md`" for wm-research-methods and the file is not
    in this zip.
    """
    if _MD_LINK.search(text):
        return True
    for match in _TICK_REF.finditer(text):
        line = _line_at(text, match.start())
        if _OTHER_SKILL.search(line):
            continue
        return True
    return False
