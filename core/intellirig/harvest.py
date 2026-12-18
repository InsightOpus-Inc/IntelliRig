# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Harvest the memory an agent keeps for this project outside the repository into it, then remove it.

    rig harvest                                   # each memory file, its text, and whether it has landed
    rig harvest --land <file> --into <path>...    # record where in the repository a file's lessons now are
    rig harvest --land <file> --dropped           # record that the person dropped what is left of it
    rig harvest --delete                          # remove what has landed, asking yes or no at a terminal

A note in the agent's own memory folder is not shared with the team, is
checked by nothing, and can be deleted by the agent
(`what-is-worth-remembering-goes-in-the-repository`). This moves it into the
repository with the person deciding each step:

1. List the files. For each lesson in one, the agent drafts a rule in the
   project's own rules folder, or a log entry, and the person keeps, edits or
   drops it. An instruction the person once gave becomes a ruling only from
   their words typed now, as an ordinary message (`rig rule`), so the
   transcript proves it.
2. `--land` records, in an append-only record, the file's hash and each path
   in the repository that now holds what it said; `--dropped`, that the person
   dropped the rest. A path that does not exist is refused.
3. `--delete` removes a file only when its current hash is recorded as landed
   or dropped, asking yes or no for each at a terminal. With no terminal it
   deletes nothing and lists what it would, so the person runs it. A file that
   changed after it landed is kept.

Claude Code's folder is read today; other agents' are a deferral of H-19.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "memory", "role": "tool", "fires": ["on-demand"],
    "reads": ["agent-memory", "memory-harvest"], "writes": ["memory-harvest", "agent-memory"],
    "summary": "move the memory an agent keeps outside the repository into it, with the person deciding each step",
}

RECORD = "rig/records/memory-harvest.json"


def folder(root: Path, home: Path | None = None) -> Path:
    """Claude Code's memory folder for this project."""
    from . import memory
    return memory._claude_project_dir(root, home or Path.home()) / "memory"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def files(root: Path, home: Path | None = None) -> list[Path]:
    d = folder(root, home)
    return sorted(p for p in d.rglob("*") if p.is_file()) if d.is_dir() else []


def record(root: Path) -> list[dict]:
    p = root / RECORD
    if not p.is_file():
        return []
    doc = json.loads(p.read_text(encoding="utf-8"))
    return list(doc.get("harvested") or []) if isinstance(doc, dict) else []


def _save(root: Path, rows: list[dict]) -> None:
    p = root / RECORD
    p.parent.mkdir(parents=True, exist_ok=True)
    doc = {"_about": "Append-only: written by `rig harvest --land`. Each row says where in the repository a memory "
                     "file the agent kept outside it now is, or that the person dropped it, keyed by the file's hash.",
           "harvested": rows}
    p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")


def status(root: Path, home: Path | None = None) -> list[dict]:
    """[{file, path, sha256, text, landed: None | {"into", "dropped"}}] for each memory file."""
    rows = record(root)
    out = []
    for p in files(root, home):
        h = digest(p)
        mine = [r for r in rows if r.get("file") == p.name and r.get("sha256") == h]
        landed = None
        if mine:
            landed = {"into": sorted({x for r in mine for x in r.get("into") or []}),
                      "dropped": any(r.get("dropped") for r in mine)}
        out.append({"file": p.name, "path": p, "sha256": h, "text": p.read_text(encoding="utf-8", errors="replace"),
                    "landed": landed})
    return out


def land(root: Path, name: str, into: list[str], dropped: bool, home: Path | None = None,
         now: str | None = None) -> str:
    """Record where a memory file's lessons now are. Raises ValueError naming what is wrong."""
    p = folder(root, home) / name
    if not p.is_file():
        raise ValueError(f"no memory file {name} in {folder(root, home)}")
    if not into and not dropped:
        raise ValueError("say where it landed (--into <path>...) or that the person dropped it (--dropped)")
    missing = [x for x in into if not (root / x).exists()]
    if missing:
        raise ValueError(f"{', '.join(missing)} does not exist in the repository: write it there first")
    row = {"file": name, "sha256": digest(p), "into": sorted(into), "dropped": dropped,
           "at": now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    _save(root, record(root) + [row])
    return f"recorded {name}: " + (", ".join(row["into"]) if into else "") + (" (the rest dropped)" if dropped else "")


def delete(root: Path, ask, home: Path | None = None, say=print) -> int:
    """Remove each landed or dropped file, asking at a terminal. With no one to ask, remove nothing."""
    rows = record(root)
    count = 0
    for f in status(root, home):
        if f["landed"] is None:
            seen = any(r.get("file") == f["file"] for r in rows)
            say(f"kept {f['file']}: " + ("it changed after it was landed; land it again" if seen
                                         else "nothing of it has landed in the repository"))
            continue
        where = ", ".join(f["landed"]["into"]) or "dropped by the person"
        if ask is None:
            say(f"would delete {f['file']} (landed: {where}); run rig harvest --delete in a terminal to answer")
            continue
        try:
            answer = ask(f"harvest: delete {f['file']} (landed: {where})? [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() in ("y", "yes"):
            f["path"].unlink()
            count += 1
            say(f"deleted {f['file']}")
        else:
            say(f"kept {f['file']}: not confirmed")
    return count


def setup_note(root: Path, home: Path | None = None) -> str | None:
    """What rig init and rig update print when the agent keeps memory outside the repository."""
    found = files(root, home)
    if not found:
        return None
    return (f"The agent keeps {len(found)} memory file(s) for this project outside the repository "
            f"({folder(root, home)}). Move them in with the person: rig harvest lists them; draft each lesson as a "
            "rule or log entry for them to keep, edit or drop, and record an instruction they gave as a ruling from "
            "their words typed now (rig rule); rig harvest --land <file> --into <path> records where each went, "
            "and --land <file> --dropped what the person dropped; then the person runs rig harvest --delete")


def _terminal_ask():
    return input if sys.stdin is not None and sys.stdin.isatty() else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig harvest", description=__doc__.split("\n\n")[0])
    ap.add_argument("--land", metavar="FILE")
    ap.add_argument("--into", nargs="*", default=[])
    ap.add_argument("--dropped", action="store_true")
    ap.add_argument("--delete", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, _ = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.harvest: {e}")
        return 1
    if a.land:
        try:
            print(land(root, a.land, list(a.into), a.dropped))
        except ValueError as e:
            print(f"harvest: {e}")
            return 1
        return 0
    if a.delete:
        delete(root, _terminal_ask())
        return 0
    found = status(root)
    if not found:
        print(f"harvest: the agent keeps no memory for this project outside the repository ({folder(root)})")
        return 0
    for f in found:
        state = ("not landed" if f["landed"] is None else
                 f"landed: {', '.join(f['landed']['into']) or 'dropped by the person'}")
        print(f"== {f['file']} ({state}; sha256 {f['sha256'][:12]})\n{f['text'].rstrip()}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
