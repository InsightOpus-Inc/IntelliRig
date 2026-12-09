# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Does the code-graph server hold the code as it is? A level-2 run (H-17, decision 11).

A project may declare a code-graph server: an index of its code that an agent
queries instead of reading files. An index behind the tree answers from code
that no longer exists, as confidently as from code that does. At a release this
run rebuilds the index (`code_graph.reindex`), lists what it holds
(`code_graph.files`, one repo path a line), and compares that list with an
independent walk of the tree: the files git tracks that `code_graph.include`
selects. A file in one and not the other is stale.

    python -m intellirig.code_graph_fresh      # exit 1, naming the stale files

With no server declared there is nothing to check, and `rig verify` says so.
"""
from __future__ import annotations

import fnmatch
import subprocess
import sys
from pathlib import Path

from . import config as rig_config, gates as rig_gates

RIG = {
    "scope": "harness", "block": "gates", "role": "gate", "fires": ["commit-l2"],
    "reads": ["config", "git-history"],
    "summary": "a declared code-graph server's index is checked against an independent walk of the tree",
}

SHOWN = 10


def tree_files(root: Path, include: list[str]) -> set[str]:
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, stdin=subprocess.DEVNULL)
    tracked = [p for p in r.stdout.decode("utf-8", "replace").split("\0") if p]
    return {p for p in tracked if not include or any(fnmatch.fnmatch(p, g) for g in include)}


def _start(root: Path, cmd: str) -> subprocess.CompletedProcess | str:
    """The command's result, or why it could not start: a missing binary is a named failure, not a traceback."""
    try:
        return rig_gates._run(rig_gates.as_argv(cmd), root)
    except OSError as e:
        return f"could not start `{cmd}`: {e}"


def index_files(root: Path, cmd: str) -> tuple[set[str] | None, str]:
    r = _start(root, cmd)
    if isinstance(r, str):
        return None, r
    if r.returncode != 0:
        tail = (r.stdout + r.stderr).strip().splitlines()
        return None, tail[-1] if tail else f"exit {r.returncode}"
    return {ln.strip().replace("\\", "/").removeprefix("./") for ln in r.stdout.splitlines() if ln.strip()}, ""


def problems(root: Path, cfg: dict) -> list[str]:
    cg = cfg["code_graph"]
    if not cg["files"]:
        return []
    if cg["reindex"]:
        r = _start(root, cg["reindex"])
        if isinstance(r, str):
            return [f"the code-graph reindex failed: {r}"]
        if r.returncode != 0:
            tail = (r.stdout + r.stderr).strip().splitlines()
            return [f"the code-graph reindex failed: {tail[-1] if tail else f'exit {r.returncode}'}"]
    held, why = index_files(root, cg["files"])
    if held is None:
        return [f"the code graph's file list could not be read: {why}"]
    tree = tree_files(root, cg["include"])
    out = []
    missing, extra = sorted(tree - held), sorted(held - tree)
    if missing:
        out.append(f"{len(missing)} file(s) in the tree and not in the code graph: {', '.join(missing[:SHOWN])}"
                   + (" ..." if len(missing) > SHOWN else ""))
    if extra:
        out.append(f"{len(extra)} file(s) in the code graph and not in the tree: {', '.join(extra[:SHOWN])}"
                   + (" ..." if len(extra) > SHOWN else ""))
    return out


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"code graph: {e}")
        return 1
    if not cfg["code_graph"]["files"]:
        print("code graph: no code-graph server is declared (config code_graph); nothing to check")
        return 0
    found = problems(root, cfg)
    if not found:
        print("code graph: the index holds the tree")
        return 0
    print("code graph: STALE")
    for p in found:
        print(f"code graph: {p}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
