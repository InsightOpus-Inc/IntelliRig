# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Which `rig` your shell finds, and the removal of the old personal launcher.

    rig command              # say which rig the shell finds, and remove old launchers
    rig command --where      # only say which rig the shell finds

`rig` is the intellirig package's command: pip, uv or pipx install it with the
package. Before H-11, joining a clone of IntelliRig also installed a personal
launcher named `rig` (in `~/.local/bin`, `~/bin` or, on Windows, the per-user
WindowsApps folder) that ran the copy of the tools inside a project's tree. In
a project that uses the package there is no such copy, and that launcher stops
every call, the agents' session guard included. `rig join` and this tool
remove it: only files that carry its mark, and they say what they removed.

In IntelliRig's own clone a tool runs as `python core/intellirig <tool>`.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "writes": ["user-command"],
    "summary": "says which `rig` the shell finds, and removes the old personal rig launcher",
}

MARK = "rig-command-launcher (IntelliRig)"
LAUNCHER = ("rig", "rig.cmd", "rig-launcher.py")
# Set to a folder to look only there; set to "-" to touch no folder (tests, CI).
ENV_DIR = "RIG_COMMAND_DIR"


def _same(a: Path, b: Path) -> bool:
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))


def _ours(path: Path) -> bool:
    try:
        return path.is_file() and MARK in path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def folders(env: dict, home: Path, windows: bool) -> list[Path]:
    """Where an old launcher may be: every folder on PATH and the person's own bin folders."""
    forced = env.get(ENV_DIR)
    if forced == "-":
        return []
    if forced:
        return [Path(forced)]
    out = [Path(p) for p in env.get("PATH", "").split(os.pathsep) if p]
    out += [home / ".local" / "bin", home / "bin"]
    if windows and env.get("LOCALAPPDATA"):
        out.append(Path(env["LOCALAPPDATA"]) / "Microsoft" / "WindowsApps")
    unique: list[Path] = []
    for f in out:
        if not any(_same(f, u) for u in unique):
            unique.append(f)
    return unique


def retire(env: dict | None = None, home: Path | None = None, windows: bool | None = None, say=print) -> list[Path]:
    """Remove every file of the old launcher that carries its mark. A different program named rig is left alone."""
    env, home = os.environ if env is None else env, home or Path.home()
    windows = (os.name == "nt") if windows is None else windows
    gone = []
    for folder in folders(env, home, windows):
        for name in LAUNCHER:
            path = folder / name
            if _ours(path):
                try:
                    path.unlink()
                    gone.append(path)
                except OSError as e:
                    say(f"the old rig launcher {path} could not be removed ({e}); remove it by hand")
    if gone:
        say("removed the old rig launcher, which ran a copy of the tools inside a project's tree: "
            + ", ".join(str(p) for p in gone))
    return gone


PROGRAMS = ("rig", "rig.exe")          # what uv and pipx install; the old launcher (`_ours`) is not one of them


def installed(env: dict | None = None, home: Path | None = None, windows: bool | None = None) -> list[tuple[Path, str]]:
    """Every IntelliRig `rig` on this machine, as (path, version): each folder on PATH and the person's own bin
    folders, each program asked its version by the path found, with a closed stdin and a time limit (H-30,
    decision 2). A program that is not IntelliRig, or does not answer, is left out."""
    env = os.environ if env is None else env
    home = home or Path.home()
    windows = (os.name == "nt") if windows is None else windows
    out: list[tuple[Path, str]] = []
    for folder in folders(env, home, windows):
        for name in PROGRAMS:
            path = folder / name
            if not path.is_file() or _ours(path) or any(_same(path, p) for p, _ in out):
                continue
            try:
                r = subprocess.run([str(path), "--version"], capture_output=True, text=True, timeout=30,
                                   env=dict(env), stdin=subprocess.DEVNULL)
            except (OSError, subprocess.SubprocessError):
                continue
            answer = (r.stdout or "").strip()
            if answer.startswith("intellirig "):
                out.append((path, answer.split(" ", 1)[1]))
    return out


def found(env: dict | None = None, say=print) -> str:
    """Which rig the shell finds: "this", "other-version", "other-program" or "none"; says what the agents meet."""
    env = os.environ if env is None else env
    first = shutil.which("rig", path=env.get("PATH"))
    hooks = "the agents' hooks run `rig guard <agent>`"
    if not first:
        say(f"no rig on PATH: {hooks}, so a session started where this environment is not active refuses every "
            "call. Start the agent from a shell with this environment active, or install rig for your user: "
            f"uv tool install intellirig=={__version__}")
        return "none"
    if _ours(Path(first)):
        say(f"the rig on PATH ({first}) is the old launcher and could not be removed: remove it by hand")
        return "other-program"
    try:
        r = subprocess.run([first, "--version"], capture_output=True, text=True, timeout=30, env=dict(env),
                           stdin=subprocess.DEVNULL)
        answer = (r.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        answer = ""
    if answer == f"intellirig {__version__}":
        in_env = sys.prefix != sys.base_prefix and _same(Path(first).parent, Path(sys.executable).parent)
        say(f"rig on PATH: {first}, intellirig {__version__}" + (
            f". It is this environment's own rig, found because the environment is active here: an agent started "
            f"anywhere else (an editor opened from the Start menu or the Dock) will not find it, and {hooks}, so "
            f"they would refuse every call. Start the agent from this shell, or install rig for your user as well: "
            f"uv tool install intellirig=={__version__}" if in_env else ""))
        return "this"
    if answer.startswith("intellirig "):
        say(f"the rig on PATH ({first}) is {answer}, and this project's environment has {__version__}: {hooks}, "
            "and they will run that one. Upgrade it, or start the agent with this environment active")
        return "other-version"
    say(f"the rig on PATH ({first}) is not IntelliRig: {hooks}, and they will refuse every call. Put this "
        "environment first on PATH, or remove or rename that program")
    return "other-program"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig command", description=__doc__.split("\n\n")[0])
    ap.add_argument("--where", action="store_true", help="only say which rig the shell finds")
    a = ap.parse_args(argv)
    if not a.where:
        retire()
    return 0 if found() == "this" else 1


if __name__ == "__main__":
    sys.exit(main())
