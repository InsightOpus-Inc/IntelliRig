# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Layer 0 of the MCP lifecycle contract: is the server's own code still current?

A local MCP server is a long-lived process. It imports the harness modules at
start and keeps them for its whole life. If a session then edits one of them,
the server keeps computing its "fresh rebuild" with the old code. Because the
contract lets a cheap server update itself when its store is stale, it rewrites
the committed store to its outdated view. A fresh command-line process
disagrees and rewrites it back. Each side reads the other's write as drift, and
the server reports a permanently false `stale`.

So every server hashes the sources it imported at start. Its freshness check
reports `broken`, with a restart instruction, when any of them has changed, and
no self-update runs.

The full contract, in order: check freshness (with a canary), update, query.
See spec/mcp-lifecycle.md.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "layer 0 of the MCP lifecycle contract: a server's own code is current before it writes",
}


def _sha(p: Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    except OSError:
        return "missing"


class SourceGuard:
    """Snapshot the server's imported sources under `roots` at construction.
    `changed()` lists the ones whose bytes differ now; empty means current."""

    def __init__(self, roots: list[Path], extra: list[Path] | None = None) -> None:
        roots = [r.resolve() for r in roots]
        files: set[Path] = {p.resolve() for p in (extra or [])}
        for mod in list(sys.modules.values()):
            f = getattr(mod, "__file__", None)
            if not f:
                continue
            try:
                p = Path(f).resolve()
            except OSError:
                continue
            if p.suffix == ".py" and any(p.is_relative_to(r) for r in roots):
                files.add(p)
        self.files: dict[Path, str] = {p: _sha(p) for p in sorted(files)}

    def changed(self) -> list[str]:
        return [p.name for p, h in self.files.items() if _sha(p) != h]

    def reason(self) -> str | None:
        ch = self.changed()
        if not ch:
            return None
        return ("SERVER CODE OUTDATED: " + ", ".join(ch) +
                " changed since this server started -- restart the server; "
                "no rebuild or self-update was performed (a stale process "
                "would rewrite the committed store to its old view)")
