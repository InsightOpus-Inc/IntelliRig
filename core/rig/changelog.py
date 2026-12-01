# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The one reader of the change log: a file of dated entries.

An entry starts on a line that opens with a list marker or heading followed by
an ISO date, and runs to the next such line:

    - **2026-03-14** Short title of the change
      **Trigger:** [cause:incident pattern:some-rule] what happened ...
      **Deferred:** [D-12-1 blocked_by:soak=7d cat:ops] what is owed ...

    ## 2026-03-15T09:30:00Z Another change

The date is the first ten characters of the timestamp. Everything before the
first entry is preamble and is ignored. Entries may be in any order; the file
is usually newest first.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

RIG = {
    "scope": "harness", "block": "causality", "role": "library", "reads": ["change-log"],
    "summary": "the one reader of the change log: splits it into dated entries",
}

ENTRY_START = re.compile(r"^(?:[-*] \*\*|#{2,4} )(\d{4}-\d{2}-\d{2})", re.M)


def entries(text: str) -> list[dict]:
    """[{id, date, title, text, line}] in file order. The id is the date plus a
    short hash of the title line, so inserting an entry never renames another."""
    starts = list(ENTRY_START.finditer(text or ""))
    out, seen = [], set()
    for i, m in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        body = text[m.start():end].rstrip()
        first = body.split("\n", 1)[0]
        title = re.sub(r"^(?:[-*] |#{2,4} )", "", first).replace("**", "").strip()
        title = re.sub(r"^\d{4}-\d{2}-\d{2}\S*\s*", "", title) or title   # the date is its own field
        eid = f"entry:{m.group(1)}-{hashlib.sha256(first.encode('utf-8')).hexdigest()[:6]}"
        if eid in seen:
            raise ValueError(f"two change-log entries share the title line: {first[:80]}")
        seen.add(eid)
        out.append({"id": eid, "date": m.group(1), "title": title[:160], "text": body,
                    "line": text.count("\n", 0, m.start()) + 1})
    return out


def read(path: Path) -> list[dict]:
    return entries(path.read_text(encoding="utf-8")) if path.exists() else []


def read_all(root: Path, cfg: dict) -> list[dict]:
    """Entries of both logs: what changed in the product, and what changed in
    the harness. One record of cause and effect, kept in two files so the two
    kinds of change never share an entry."""
    out = [{**e, "log": "product"} for e in read(root / cfg["paths"]["change_log"])]
    out += [{**e, "log": "harness"} for e in read(root / cfg["paths"]["harness_log"])]
    return out
