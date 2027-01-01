# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Migrations: what `rig update` does to a project whose harness files a later version keeps elsewhere.

A release that moves where a project's harness files live ships a migration that moves a project set up by the
version before it (rule a-layout-change-ships-its-migration; CONTRIBUTING.md, "Writing a migration"). Each is a
module here, listed in REGISTRY in version order, holding:

    ID       a short name, unique
    TARGET   the version it brings a project to
    SUMMARY  one line, for the harness log: what the project looks like after it
    plan(tree, ctx) -> list[str]
             reads and changes the project through `tree`, a Tree, and returns what the owner should be told.
             It raises MigrationError when the project cannot be moved; nothing is written then.

`rig update` runs, in version order, every migration whose target is above the project's version and not above
the running one. All are planned on one Tree first; the files are written only when every one of them planned.
There are no down-migrations: the update refuses while the harness's own files have uncommitted changes, so its
diff is the update alone and git undoes it.
"""
from __future__ import annotations

import importlib
import re
import subprocess
from pathlib import Path

from .. import requirement

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "the migrations rig update runs, in version order, on a project an earlier version laid out",
}

REGISTRY = ("m0_12_0_seeds", "m0_13_0_recall", "m0_17_0_ci",
            "m0_25_8_codex_windows")            # in version order; tests/test_migrations.py holds every module to it


class MigrationError(Exception):
    pass


class Tree:
    """The project as the migrations planned so far would leave it. Reads see the planned changes; writes and
    removals are recorded, and made only by write_out()."""

    def __init__(self, root: Path):
        self.root = root
        self.ops: dict[str, bytes | None] = {}      # path -> new bytes, or None for removed
        self.log: list[tuple[str, str, str]] = []   # (migration id, "write" | "remove", path), in order
        self.by = ""

    def _disk(self, rel: str) -> Path:
        return self.root / rel

    def read_bytes(self, rel: str) -> bytes | None:
        if rel in self.ops:
            return self.ops[rel]
        p = self._disk(rel)
        return p.read_bytes() if p.is_file() else None

    def read_text(self, rel: str) -> str | None:
        data = self.read_bytes(rel)
        return None if data is None else data.decode("utf-8")

    def exists(self, rel: str) -> bool:
        return self.read_bytes(rel) is not None

    def files(self, prefix: str) -> list[str]:
        """Every file under the folder `prefix`, as it would be."""
        prefix = prefix.rstrip("/") + "/"
        base = self._disk(prefix)
        have = {p.relative_to(self.root).as_posix() for p in base.rglob("*") if p.is_file()} if base.is_dir() else set()
        have |= {r for r, d in self.ops.items() if d is not None and r.startswith(prefix)}
        return sorted(r for r in have if self.ops.get(r, b"") is not None)

    def write(self, rel: str, data: bytes | str) -> None:
        if isinstance(data, str):
            data = data.encode("utf-8")
        if self.read_bytes(rel) == data:
            return
        self.ops[rel] = data
        self.log.append((self.by, "write", rel))

    def remove(self, rel: str) -> None:
        if not self.exists(rel):
            return
        self.ops[rel] = None
        self.log.append((self.by, "remove", rel))

    def changes(self, mid: str | None = None) -> list[tuple[str, str]]:
        """(what, path) of each path's final change, optionally only those a migration made."""
        last = {}
        for who, what, rel in self.log:
            if mid is None or who == mid:
                last[rel] = "remove" if self.ops.get(rel, b"") is None else ("add" if not self._disk(rel).is_file() else "change")
        return sorted(((w, r) for r, w in last.items()), key=lambda x: x[1])

    def write_out(self) -> None:
        for rel, data in sorted(self.ops.items()):
            p = self._disk(rel)
            if data is None:
                if p.is_file():
                    p.unlink()
                    _prune(p.parent, self.root)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                if not p.is_file() or p.read_bytes() != data:
                    p.write_bytes(data)


def _prune(d: Path, root: Path) -> None:
    while d != root and d.is_dir() and not any(d.iterdir()):
        d.rmdir()
        d = d.parent


# ------------------------------------------------------------------ the registry and the chain

def load(registry=REGISTRY) -> list:
    out = []
    for name in registry:
        out.append(name if not isinstance(name, str) else importlib.import_module(f"{__name__}.{name}"))
    return out


def key(version: str) -> tuple:
    """A version's release parts, padded, so 0.12 and 0.12.0 compare equal."""
    r = requirement._release(str(version))
    return r + (0,) * (8 - len(r))


def project_version(requires) -> str | None:
    """The version a project was set up or last updated with: its config's pinned requirement."""
    for req in requirement.package_requirements(requires or []):
        m = re.search(r"==\s*([0-9][\w.+-]*)", req)
        if m:
            return m.group(1)
    return None


def pending(at: str | None, running: str, registry=REGISTRY) -> list:
    """The migrations a project at version `at` runs to reach `running`, in version order."""
    if at is None:
        return []
    return sorted((m for m in load(registry) if key(at) < key(m.TARGET) <= key(running)), key=lambda m: key(m.TARGET))


def plan_all(root: Path, chain: list, ctx: dict) -> tuple[Tree, list[tuple[object, list[str]]]]:
    """Plan every migration on one Tree. Raises MigrationError naming the one that failed; nothing is written."""
    tree, done = Tree(root), []
    for m in chain:
        tree.by = m.ID
        try:
            notes = m.plan(tree, ctx) or []
        except MigrationError as e:
            raise MigrationError(f"the migration {m.ID} (to {m.TARGET}) cannot run: {e}") from e
        done.append((m, list(notes)))
    return tree, done


def render(tree: Tree, done: list) -> str:
    out = [f"migrations ({len(done)}), in order:"]
    for m, notes in done:
        out.append(f"  {m.ID} (to {m.TARGET}): {m.SUMMARY}")
        out += [f"    {what} {rel}" for what, rel in tree.changes(m.ID)]
        out += [f"    note: {n}" for n in notes]
    return "\n".join(out)


HARNESS_PATHS = ("rig.config.json", "rig", "docs/templates", ".githooks", "AGENTS.md", "CLAUDE.md", ".cursor", ".codex")


def uncommitted(root: Path, paths=HARNESS_PATHS) -> list[str]:
    """The harness's own files with changes git has not committed (untracked ones included)."""
    r = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all", "--", *paths],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if r.returncode:
        raise MigrationError(f"git status failed here: {r.stderr.strip()}")
    return [ln[3:].strip().strip('"') for ln in r.stdout.splitlines() if ln.strip()]
