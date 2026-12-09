# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The naming gate: a term the project never names stays out of what it commits.

The terms are kept as hashes (config `privacy.term_hashes`), so the config does
not name what it hides. A term is normalised to lower case letters and digits:
"Some Name", "some-name" and "SomeName" are one term. The gate hashes every
word, and every run of up to three words joined without separators, of each
staged file's text, and fails on a match. It names the file and the line,
never the term.

    python -m intellirig.privacy --check          # the staged text (the level-1 gate)
    python -m intellirig.privacy --check --tree   # every tracked file
    python -m intellirig.privacy --hash           # read terms from stdin, one per line; print their hashes

Passes with no hashes configured. See H-16, decision 13.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l1", "on-demand"],
    "reads": ["config", "staged-files"], "writes": [],
    "summary": "the naming gate: a term kept as a hash in privacy.term_hashes appears in no staged file",
}

_WORD = re.compile(r"[A-Za-z0-9]+")
RUN = 3


def normalise(term: str) -> str:
    return "".join(_WORD.findall(term)).lower()


def term_hash(term: str) -> str:
    return hashlib.sha256(normalise(term).encode("utf-8")).hexdigest()


def hits(text: str, hashes: set[str]) -> list[int]:
    """Line numbers (from 1) holding a hashed term, as one word or a run of up to three."""
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        words = [w.lower() for w in _WORD.findall(line)]
        if any(hashlib.sha256("".join(words[i:i + k]).encode("utf-8")).hexdigest() in hashes
               for i in range(len(words)) for k in range(1, RUN + 1) if i + k <= len(words)):
            out.append(n)
    return out


def _git(root: Path, *args: str) -> bytes:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else b""


def files(root: Path, tree: bool) -> list[tuple[str, bytes]]:
    """(path, content): the staged version of each staged file, or every tracked file as it is in the tree."""
    if tree:
        names = _git(root, "ls-files", "-z").decode("utf-8", "replace").split("\0")
        return [(n, (root / n).read_bytes()) for n in names if n and (root / n).is_file()]
    names = _git(root, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").decode("utf-8", "replace")
    return [(n, _git(root, "show", f":{n}")) for n in names.split("\0") if n]


def check(root: Path, cfg: dict, tree: bool = False) -> tuple[int, list[str]]:
    hashes = {str(h).lower() for h in cfg["privacy"]["term_hashes"]}
    if not hashes:
        return 0, ["privacy: no terms configured (privacy.term_hashes)"]
    found = []
    for name, data in files(root, tree):
        if b"\0" in data[:8000]:
            continue                                      # binary
        for n in hits(data.decode("utf-8", "replace"), hashes):
            found.append(f"FAIL {name}:{n} names a term this project never names (privacy.term_hashes)")
    if found:
        return 1, found + [f"privacy: {len(found)} line(s) name a term this project never names; reword them"]
    return 0, [f"privacy: {len(hashes)} term(s), none named in the {'tracked' if tree else 'staged'} files"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="intellirig.privacy", description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--tree", action="store_true", help="every tracked file, not only the staged ones")
    ap.add_argument("--hash", action="store_true", help="hash the terms read from stdin, one per line")
    a = ap.parse_args(argv)
    if a.hash:
        for line in sys.stdin.read().splitlines():
            if normalise(line):
                print(term_hash(line))
        return 0
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.privacy: {e}")
        return 1
    code, lines = check(root, cfg, a.tree)
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main())
