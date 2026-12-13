# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Which tests cover a file (H-23, D-H-13-6).

An ordinary commit runs the tests that cover the code it changes, and a changed
code file that no test covers is refused. What covers a file is the union of:

- the project's declared map, `tests.map` in rig.config.json: a code glob to the
  test files, folders or globs that cover it;
- for a Python file, with `tests.references` on, every test file that names the
  module: dotted (`pkg.mod`), by file name (`mod.py`), or in an import
  (`from <...pkg> import ... mod`, `import pkg.mod`).

A changed test file covers itself. A code file listed in `tests.exempt` needs
no test; its reason is shown.

    rig testmap <path>...   each path's tests, and where each came from
    rig testmap --check     every code file with no test and no exemption (exit 1 when there is one)

Globs are read as the rest of the harness reads them (fnmatch, where `*`
crosses folders), and `**/` may stand for no folder at all.
"""
from __future__ import annotations

import fnmatch
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

RIG = {
    "scope": "harness", "block": "gates", "role": "tool", "fires": ["commit-l1", "on-demand"],
    "reads": ["config"],
    "summary": "which tests cover a file: the declared map and the tests that name a module; runs a commit's tests",
}


def matches(rel: str, glob: str) -> bool:
    """`rel` (forward slashes) against one glob: fnmatch, a folder's `/**`, and `**/` standing for no folder."""
    glob = glob.replace("\\", "/")
    if glob.endswith("/**") and rel.startswith(glob[:-2]):
        return True
    return fnmatch.fnmatch(rel, glob) or fnmatch.fnmatch(rel, glob.replace("**/", ""))


def any_match(rel: str, globs) -> bool:
    return any(matches(rel, g) for g in globs or [])


def tracked(root: Path) -> list[str]:
    """Every file git tracks, and every file staged to be added."""
    r = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=root,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return sorted({ln.strip().replace("\\", "/") for ln in r.stdout.splitlines() if ln.strip()})


def is_test(rel: str, t: dict) -> bool:
    return any_match(rel, t.get("paths"))


def is_code(rel: str, t: dict) -> bool:
    return any_match(rel, t.get("code")) and not is_test(rel, t)


def _names(rel: str) -> tuple[str, str, str]:
    """(the module, its package, its file name) of a Python file; a package's `__init__.py` is the package."""
    p = Path(rel)
    if p.name == "__init__.py":
        return p.parent.name, p.parent.parent.name, ""
    return p.stem, p.parent.name, p.name


def references(rel: str, text: str) -> bool:
    """Does a test file's text name the Python file `rel`?"""
    if not rel.endswith(".py"):
        return False
    mod, pkg, name = _names(rel)
    m, k = re.escape(mod), re.escape(pkg)
    if name and re.search(rf"(?<![\w.]){re.escape(name)}\b", text):
        return True
    if pkg and re.search(rf"(?<![\w-]){k}\.{m}\b", text):
        return True
    if pkg and re.search(rf"\bfrom\s+[\w.]*\b{k}\s+import\s+(?:\([^)]*|[^\n]*)\b{m}\b", text):
        return True
    if not name:     # a package: importing it
        return bool(re.search(rf"\b(?:import|from)\s+(?:[\w.]+\.)?{m}\b", text))
    return False


@dataclass
class Cover:
    path: str
    tests: dict = field(default_factory=dict)       # test file -> where it came from
    exempt: str = ""

    @property
    def covered(self) -> bool:
        return bool(self.tests) or bool(self.exempt)


class Map:
    def __init__(self, root: Path, cfg: dict, files: list[str] | None = None):
        self.root = root
        self.t = cfg.get("tests") or {}
        self.files = tracked(root) if files is None else files
        self.tests = [f for f in self.files if is_test(f, self.t)]
        self._text: dict[str, str] = {}

    def text(self, rel: str) -> str:
        if rel not in self._text:
            try:
                self._text[rel] = (self.root / rel).read_text(encoding="utf-8", errors="replace")
            except OSError:
                self._text[rel] = ""
        return self._text[rel]

    def declared(self, target: str) -> list[str]:
        """The test files a map value names: a file, a folder, or a glob."""
        target = target.replace("\\", "/").rstrip("/")
        return [f for f in self.tests if f == target or f.startswith(target + "/") or matches(f, target)]

    def cover(self, rel: str) -> Cover:
        rel = rel.replace("\\", "/")
        c = Cover(rel)
        if is_test(rel, self.t):
            c.tests[rel] = "the test file itself"
            return c
        for glob, targets in (self.t.get("map") or {}).items():
            if matches(rel, glob):
                for target in targets:
                    for f in self.declared(target):
                        c.tests.setdefault(f, f"tests.map: {glob}")
        if self.t.get("references", True):
            for f in self.tests:
                if f not in c.tests and references(rel, self.text(f)):
                    c.tests[f] = "names the module"
        for glob, why in (self.t.get("exempt") or {}).items():
            if matches(rel, glob):
                c.exempt = f"tests.exempt: {glob}: {why}"
                break
        return c

    def uncovered(self, paths: list[str]) -> list[str]:
        return [p for p in paths if is_code(p, self.t) and not self.cover(p).covered]


def staged(root: Path) -> tuple[list[str], list[str]]:
    """(every path the commit stages, the ones it adds or changes rather than deletes)."""
    def names(*extra):
        r = subprocess.run(["git", "diff", "--cached", "--name-only", *extra], cwd=root, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        return [ln.strip().replace("\\", "/") for ln in r.stdout.splitlines() if ln.strip()]
    return names(), names("--diff-filter=d")


def for_change(root: Path, cfg: dict, paths: list[str]) -> tuple[list[str], list[str]]:
    """(the test files covering the code and test files in `paths`, the code files among them no test covers)."""
    m = Map(root, cfg)
    t = m.t
    run: dict[str, None] = {}
    for p in paths:
        if is_code(p, t) or is_test(p, t):
            for f in m.cover(p).tests:
                if (root / f).is_file():
                    run[f] = None
    return sorted(run), m.uncovered(paths)


def split(files: list[str], n: int) -> list[list[str]]:
    """`files` shared among at most `n` runs, whole files each, none empty."""
    n = max(1, min(n, len(files)))
    return [files[i::n] for i in range(n)]


def refusal(paths: list[str]) -> str:
    return ("no test covers " + ", ".join(paths) + ". Map a test to it in rig.config.json `tests.map`, or exempt it "
            "in `tests.exempt` with the reason no test covers it; `rig testmap <path>` shows what covers a file")


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    from . import config as rig_config
    root, cfg = rig_config.load()
    m = Map(root, cfg)
    if argv[:1] == ["--check"]:
        code = [f for f in m.files if is_code(f, m.t) and (root / f).is_file()]
        missing = m.uncovered(code)
        for p in missing:
            print(f"  no test: {p}")
        print(f"rig testmap: {len(code)} code file(s), {len(missing)} with no test and no exemption")
        return 1 if missing else 0
    if not argv or argv[0].startswith("-"):
        print("usage: rig testmap <path>...   or   rig testmap --check")
        return 2
    for p in argv:
        rel = p.replace("\\", "/")
        c = m.cover(rel)
        kind = "code" if is_code(rel, m.t) else "test" if is_test(rel, m.t) else "not code"
        print(f"{rel} ({kind})")
        for f, why in sorted(c.tests.items()):
            print(f"  {f}  ({why})")
        if c.exempt:
            print(f"  exempt: {c.exempt}")
        if not c.covered:
            print("  no test covers it" + ("; a commit changing it is refused" if kind == "code" else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
