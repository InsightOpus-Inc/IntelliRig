# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The instruction file does not grow without a record. A level-1 gate (H-17, decision 12).

An agent's instruction file (CLAUDE.md, AGENTS.md) is read at the start of
every session, and a long one is cut: what falls past the cut is not read at
all. Each line added is a cost every session pays. So the file is a ratchet:
a commit may shrink it freely, and grows it only when a log entry it stages
names the file, which puts the growth and its reason on the record.

    python -m intellirig.ratchet       # exit 1 when a file grows with no entry naming it
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from . import config as rig_config, gates as rig_gates

RIG = {
    "scope": "harness", "block": "gates", "role": "gate", "fires": ["commit-l1"],
    "reads": ["instruction-files", "change-log"],
    "summary": "an agent's instruction file grows only with a log entry naming it",
}


def instruction_files() -> list[str]:
    from .init import INSTRUCTION_FILE
    return sorted(set(INSTRUCTION_FILE.values()))


def _lines(root: Path, spec: str) -> int | None:
    r = subprocess.run(["git", "-C", str(root), "show", spec], capture_output=True, stdin=subprocess.DEVNULL)
    return len(r.stdout.decode("utf-8", "replace").splitlines()) if r.returncode == 0 else None


def problems(root: Path, cfg: dict) -> list[str]:
    if rig_config.personal(cfg):
        return []                       # H-20: the team's instruction files are the team's; nothing logs them here
    staged = set(rig_gates.staged_files(root))
    out = []
    for rel in instruction_files():
        if rel not in staged:
            continue
        before, after = _lines(root, f"HEAD:{rel}"), _lines(root, f":{rel}")
        if before is None or after is None or after <= before:
            continue                                  # new, removed, or not grown
        if not rig_gates.staged_log_names(root, cfg, rel):
            out.append(f"{rel} grows from {before} to {after} lines, and no log entry this commit stages names it. "
                       f"Every session reads it, and a long one is cut: shorten it, or name `{rel}` in the entry "
                       "that says why it grows")
    return out


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"ratchet: {e}")
        return 1
    found = problems(root, cfg)
    for p in found:
        print(f"ratchet: {p}")
    if not found:
        print("ratchet: no instruction file grows unrecorded")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
