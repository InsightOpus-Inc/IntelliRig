# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Where a project already records that a dependency is held back on purpose.

A scanner finding that the owner has already decided about should not raise
the alarm again, and there is no suppression list here to rot. Intent is read
from the two records that already hold it:

  the manifest   an upper bound (`pkg>=1.3,<2.0`) or a `# hold:` token after an
                 exact pin (`pkg==1.30.0  # hold: 2.x changes the init call`)
  a deferral     an OPEN deferral in the change log whose sentence names the package

The hold marker is a token, never inferred from the prose of a comment: a
guard that matches the words explaining a decision matches every explanation.
"""
from __future__ import annotations

import re
from pathlib import Path

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "library", "reads": ["manifests", "change-log", "causal-graph"],
    "summary": "deliberate holds, read from manifest upper bounds, hold: tokens and open deferrals",
}

_NAME = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", (name or "").lower())


def ceilinged(root: Path, manifests: list[str]) -> set[str]:
    """Packages a requirements-style manifest declares are held back."""
    out = set()
    for rel in manifests:
        p = root / rel
        if not p.is_file():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            code, _, comment = line.partition("#")
            m = _NAME.match(code.strip())
            if m and ("<" in code or re.match(r"\s*hold:", comment)):
                out.add(norm(m.group(1)))
    return out


def deferred_words(root: Path, rig_cfg: dict) -> set[str]:
    """Every word in the sentence that follows an OPEN deferral's id in the
    change log. The ids come from the causal graph; the words that say what
    was deferred are in the text."""
    from intellirig import causal_graph as cg

    graph = cg.build(root, rig_cfg)
    open_ids = [did for did, _ in cg.open_deferrals(graph)]
    log = root / rig_cfg["paths"]["change_log"]
    if not open_ids or not log.is_file():
        return set()
    text, words = log.read_text(encoding="utf-8"), set()
    for did in open_ids:
        for m in re.finditer(re.escape(did), text):
            # From the id to the next semicolon or line end, past its own tokens.
            chunk = re.split(r"[;\n]", text[m.end(): m.end() + 400])[0]
            words |= {norm(w.strip("`,.()[]")) for w in chunk.split() if ":" not in w}
    words.discard("")
    return words
