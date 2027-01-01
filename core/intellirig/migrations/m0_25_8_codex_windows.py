# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""0.25.8: the session guard starts in Codex on Windows (H-41, Amendment 1).

Codex starts a hook in the session's own shell, which on Windows is PowerShell. The hook line every version before
this one shipped is written for a POSIX shell: PowerShell stopped at a parser error, and Codex let the call run. The
update itself brings the fix, as for any update: it rewrites `.codex/hooks.json`, which now holds a `commandWindows`
line, and declares that line on the surface.

This migration changes no file. It tells the owner of a project with Codex what no file says: that the guard did not
run there, and that a changed hook is one each member has to trust again.
"""
from __future__ import annotations

import json

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "migration to 0.25.8: tells a project with Codex that its guard did not run on Windows, and what to do",
}

ID = "0.25.8-codex-windows"
TARGET = "0.25.8"
SUMMARY = "the session guard starts in Codex on Windows"

HOOKS = ".codex/hooks.json"


def plan(tree, ctx) -> list[str]:
    try:
        raw = json.loads(tree.read_text(HOOKS) or "{}")
    except ValueError:
        raw = {}
    groups = (raw.get("hooks") or {}).get("PreToolUse") if isinstance(raw, dict) and isinstance(raw.get("hooks"), dict) else []
    ours = any("guard codex" in str(h.get("command")) for g in groups or [] if isinstance(g, dict)
               for h in g.get("hooks") or [] if isinstance(h, dict))
    if not ours:
        return []
    return ["until now the session guard did not run in Codex on Windows: its hook line was not one PowerShell can read, "
            "and Codex let every call through. The commit gates did run. The updated .codex/hooks.json holds a line for "
            "Windows",
            "each member who uses Codex reviews and trusts the changed hook again, with /hooks in Codex: until then it "
            "does not run, on any system"]
