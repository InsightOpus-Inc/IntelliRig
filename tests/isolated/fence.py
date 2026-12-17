# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The fence around a test that judges scripts (H-27, decisions 23 to 25).

A test of the script check, of the guard's `script_check` kind or of the script gate reads text and never runs
it. Three things hold that, each on its own:

    install()       replaces the process starter for the test: anything but ShellCheck with its fixed flags,
                    PowerShell with the check's helper, or `git` fails the test before a process starts
    a canary        a file in the test's folder; `alive()` fails the test when it is gone
    write_script()  refuses to write a fixture holding a deleting command unless its first command is `exit 0`
                    (shell) or `return` (PowerShell) and every variable on a deleting line is assigned to a folder
                    that does not exist, inside the test's own temporary folder

A test module defines its own autouse fixture over these, because a fixture is not imported from a conftest:

    @pytest.fixture(autouse=True)
    def fenced(monkeypatch, tmp_path):
        started, canary = fence.install(monkeypatch, tmp_path)
        yield started
        fence.alive(canary)
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from intellirig import script_check

DELETING = re.compile(r"(?i)(?:^|[\s;&|(])(?:rm|rmdir|find|Remove-Item|del|erase|rd|ri)\s|Directory\]::Delete")


def install(monkeypatch, tmp_path: Path, also: tuple[str, ...] = ("git",)) -> tuple[list, Path]:
    """Fence the process starter and write the canary. Returns (the argument lists started, the canary)."""
    real = subprocess.Popen
    started: list[list[str]] = []

    class Fenced(real):
        def __init__(self, args, *a, **k):
            argv = [str(x) for x in args] if isinstance(args, (list, tuple)) else [str(args)]
            if k.get("shell") or not isinstance(args, (list, tuple)):
                raise AssertionError(f"a test started a shell: {argv!r}")
            stem = Path(argv[0]).name.lower()
            stem = stem[:-4] if stem.endswith(".exe") else stem
            if stem not in also:                            # `git`: the tests' own repositories
                try:
                    script_check.allowed(argv)
                except script_check.NotAllowed as why:
                    raise AssertionError(f"a test started `{argv[0]}`: {why}") from None
            started.append(argv)
            super().__init__(args, *a, **k)

    monkeypatch.setattr(subprocess, "Popen", Fenced)
    canary = tmp_path / "canary.txt"
    canary.write_text("alive", encoding="utf-8")
    return started, canary


def alive(canary: Path) -> None:
    assert canary.is_file() and canary.read_text(encoding="utf-8") == "alive", "the canary is gone"


def absent(tmp_path: Path) -> str:
    """A folder inside the test's own temporary folder that does not exist."""
    return (tmp_path / "absent" / "nothing-here").as_posix()


def inert_problems(text: str, ps: bool) -> list[str]:
    """Why a fixture with a deleting command is not safe to have on disk."""
    if not DELETING.search(text):
        return []
    rows = [r.strip() for r in text.replace("\r", "").split("\n")]
    code = [r for r in rows if r and not r.startswith("#")]
    out = []
    if not code or code[0] != ("return" if ps else "exit 0"):
        out.append("the first command is not `return` / `exit 0`")
    for row in code:
        if not DELETING.search(" " + row):
            continue
        if re.search(r"\s[/\\][A-Za-z]|\s[A-Za-z]:[/\\]", row):
            out.append(f"a fixed absolute path on a deleting line: {row}")
        for name in set(re.findall(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)", row)) - {"true", "false", "null"}:
            assigned = re.search(r"(?m)^\s*\$?" + name + r"\s*=.*absent", text) or re.search(
                r"\bfor\s+" + name + r"\s+in\b", text)
            if not assigned:
                out.append(f"`{name}` on a deleting line is not assigned to the absent folder")
    return out


def write_script(tmp_path: Path, name: str, rows: list[str], first: str | None = None, eol: str = "\n",
                 top: str | None = "#!/bin/bash") -> Path:
    """Write a fixture script under the test's folder. One with a deleting command must be inert, or the test
    fails here, before the file exists."""
    ps = name.lower().endswith((".ps1", ".psm1"))
    head = [] if ps or top is None else [top]
    text = eol.join(head + [first or ("return" if ps else "exit 0")] + rows) + eol
    problems = inert_problems(text, ps)
    assert not problems, problems
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path
