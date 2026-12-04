# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Where a file the record names went when it moved.

The change log names files by path: an entry's `files:`, a deferral's
`files:`, a path in its prose. A rename leaves those paths behind. Without a
record of the move, an open deferral names a file that no longer exists, and
the lookup on the moved file returns nothing of its history.

`rig/records/moves.json` is that record: a list of `{"from", "to", "commit"}`.
It is generated, never hand-edited. `rig regen` adds every rename git reports
(committed, and staged in this commit) of a path the change log names, and
keeps what it recorded before. Readers follow a path through the record to
where it is now.

    python -m intellirig.moves            # the moves on record
    python -m intellirig.moves --write    # add the renames git reports
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "reads": ["change-log", "moves"], "writes": ["moves"],
    "summary": "the record of where moved files went, so the change log's paths still resolve",
}


# How alike two files must be for git to call the pair a move. Below git's default 50%, because a file
# that moves into a package is often rewritten as it goes (update.py became intellirig/update.py at 40%).
SIMILAR = "-M40%"


def _git(root: Path, *args: str) -> str:
    args = tuple(SIMILAR if a == "-M" else a for a in args)
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else ""


def _norm(p: str) -> str:
    p = p.replace("\\", "/")
    return p[2:] if p.startswith("./") else p


def load(root: Path, cfg: dict) -> dict[str, str]:
    """{old path: new path}, as recorded. Missing or unreadable: no moves."""
    path = root / cfg["paths"]["moves"]
    try:
        rows = json.loads(path.read_text(encoding="utf-8")).get("moves", [])
    except (OSError, ValueError, AttributeError):
        return {}
    return {_norm(r["from"]): _norm(r["to"]) for r in rows if isinstance(r, dict) and r.get("from") and r.get("to")}


def current(root: Path, cfg: dict) -> dict[str, str]:
    """The record, plus the renames staged in this commit: a check before regen still sees the move."""
    out = load(root, cfg)
    for a, b in _renames(_git(root, "diff", "--cached", "-M", "--name-status")):
        out.setdefault(a, b)
    return out


def resolve(path: str, moves: dict[str, str]) -> str:
    """Where `path` is now: followed through every recorded move, stopping at a cycle."""
    seen, cur = set(), _norm(path)
    while cur in moves and cur not in seen:
        seen.add(cur)
        cur = moves[cur]
    return cur


def _renames(text: str) -> list[tuple[str, str]]:
    out = []
    for line in text.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].startswith("R"):
            out.append((_norm(parts[1]), _norm(parts[2])))
    return out


def discover(root: Path) -> list[dict]:
    """Every rename git reports: committed, oldest first, then staged in this commit."""
    found: list[dict] = []
    sha = ""
    for line in _git(root, "log", "--reverse", "-M", "--name-status", "--format=@%H").splitlines():
        if line.startswith("@"):
            sha = line[1:11]
        else:
            found += [{"from": a, "to": b, "commit": sha} for a, b in _renames(line)]
    found += [{"from": a, "to": b, "commit": "staged"}
              for a, b in _renames(_git(root, "diff", "--cached", "-M", "--name-status"))]
    return found


_PATHLIKE = re.compile(r"[\w.-]+(?:/[\w.-]+)+|\b[\w-]+\.[A-Za-z]\w*\b")    # a path, or a file at the root


def named_in_log(root: Path, cfg: dict) -> set[str]:
    """Every path-shaped string the change log holds: a move matters only if the record names its old path."""
    try:
        from . import changelog
        text = "\n".join(e["text"] for e in changelog.read_all(root, cfg))
    except Exception:
        return set()
    return {_norm(m) for m in _PATHLIKE.findall(text)}


def build(root: Path, cfg: dict) -> list[dict]:
    """The record: what was recorded before, plus each new rename of a path the log names."""
    path = root / cfg["paths"]["moves"]
    try:
        rows = [r for r in json.loads(path.read_text(encoding="utf-8")).get("moves", []) if isinstance(r, dict)]
    except (OSError, ValueError, AttributeError):
        rows = []
    named = named_in_log(root, cfg)
    have = {(r.get("from"), r.get("to")) for r in rows}
    staged = [i for i, r in enumerate(rows) if r.get("commit") == "staged"]
    committed = {(m["from"], m["to"]): m["commit"] for m in discover(root) if m["commit"] != "staged"}
    for i in staged:                                    # a move recorded while staged is now committed
        key = (rows[i]["from"], rows[i]["to"])
        if key in committed:
            rows[i] = {**rows[i], "commit": committed[key]}
    for m in discover(root):
        if m["from"] in named and (m["from"], m["to"]) not in have:
            rows.append(m)
            have.add((m["from"], m["to"]))
    return rows


def to_text(rows: list[dict]) -> str:
    return json.dumps({"_about": "GENERATED by rig regen (python -m intellirig.moves --write). Never hand-edit. "
                                 "Where each file the change log names went when it moved.",
                       "moves": rows}, indent=1, ensure_ascii=False) + "\n"


def write(root: Path, cfg: dict) -> int:
    rows = build(root, cfg)
    path = root / cfg["paths"]["moves"]
    if not rows and not path.exists():
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_text(rows), encoding="utf-8", newline="\n")
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    from . import config as rig_config
    argv = sys.argv[1:] if argv is None else argv
    try:
        root, cfg = rig_config.load(Path.cwd())
    except rig_config.ConfigError as e:
        print(f"intellirig.moves: {e}")
        return 2
    if "--write" in argv:
        print(f"moves: {write(root, cfg)} on record")
        return 0
    for old, new in sorted(load(root, cfg).items()):
        print(f"{old} -> {new}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
