# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Install the `rig` command, so no one types the Python path.

    rig command              # install or refresh it (join and bootstrap do this)
    rig command --where      # where it is installed, and whether your shell finds it
    rig command --remove     # take it away

After this, in any project that carries a harness, from any folder inside it:

    rig status        rig join        rig regen        rig <any tool>

The command is one small launcher per person, not per project. It looks
upward from the folder you are in for `rig.config.json` and runs that
project's own copy of the tools, so two projects on different versions of the
harness each get their own.

It is written to a folder that is already on your PATH and belongs to you.
It never edits PATH or a shell profile: when no such folder is on PATH it
says which line to add. It never replaces a different program named `rig`.
The long form, `python rig/tools/rig <tool>`, always works without it.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "writes": ["user-command"],
    "summary": "installs the `rig` command on this machine, so tools run as `rig status`, `rig join`, `rig regen`",
}

MARK = "rig-command-launcher (IntelliRig)"
# Set to a folder to install there; set to "-" to install nothing (tests, CI).
ENV_DIR = "RIG_COMMAND_DIR"
PROBE = "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"

FINDER = f'''"""{MARK}: run the harness of the project you are standing in."""
import subprocess
import sys
from pathlib import Path


def main():
    here = Path.cwd().resolve()
    for folder in (here, *here.parents):
        if (folder / "rig.config.json").is_file():
            for tools in ("rig/tools/rig", "core/rig"):
                if (folder / tools / "__main__.py").is_file():
                    return subprocess.call([sys.executable, str(folder / tools), *sys.argv[1:]])
            print(f"rig: {{folder}} has a rig.config.json and no tools folder (rig/tools/rig)", file=sys.stderr)
            return 2
    print("rig: no harness here. There is no rig.config.json in this folder or any folder above it.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
'''

POSIX = f'''#!/bin/sh
# {MARK}
here=$(dirname "$0")
for py in python3 python py; do
  if "$py" -c '{PROBE}' >/dev/null 2>&1; then
    exec "$py" "$here/rig-launcher.py" "$@"
  fi
done
echo "rig: no Python 3.10 or newer found (tried python3, python, py)" >&2
exit 127
'''

WINDOWS = f'''@echo off
rem {MARK}
setlocal
set "RIGPY="
python -c "{PROBE}" 1>nul 2>nul && set "RIGPY=python"
if not defined RIGPY py -3 -c "{PROBE}" 1>nul 2>nul && set "RIGPY=py -3"
if not defined RIGPY python3 -c "{PROBE}" 1>nul 2>nul && set "RIGPY=python3"
if not defined RIGPY goto :nopython
rem The tool's exit code is the command's: a gate or a script that calls rig must see a failure.
%RIGPY% "%~dp0rig-launcher.py" %*
exit /b %ERRORLEVEL%
:nopython
1>&2 echo rig: no Python 3.10 or newer found. Tried python, py and python3.
exit /b 127
'''


def _same(a: Path, b: Path) -> bool:
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))


def on_path(folder: Path, env: dict) -> bool:
    return any(p and _same(Path(p), folder) for p in env.get("PATH", "").split(os.pathsep))


def choose(env: dict, home: Path, windows: bool) -> tuple[Path | None, bool]:
    """(the folder to install into, whether the shell already looks there)."""
    forced = env.get(ENV_DIR)
    if forced == "-":
        return None, False
    if forced:
        return Path(forced), on_path(Path(forced), env)
    mine = [home / ".local" / "bin", home / "bin"]
    if windows and env.get("LOCALAPPDATA"):
        # Per-user, on PATH on every current Windows, and where Windows itself puts command aliases.
        mine.append(Path(env["LOCALAPPDATA"]) / "Microsoft" / "WindowsApps")
    for folder in mine:
        if folder.is_dir() and on_path(folder, env) and os.access(folder, os.W_OK):
            return folder, True
    return mine[0], False


def files(windows: bool) -> dict[str, tuple[str, str]]:
    """name -> (text, line ending). The sh launcher is written on Windows too, for Git Bash."""
    out = {"rig-launcher.py": (FINDER, "\n"), "rig": (POSIX, "\n")}
    if windows:
        out["rig.cmd"] = (WINDOWS, "\r\n")
    return out


def _ours(path: Path) -> bool:
    try:
        return MARK in path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def install(env: dict | None = None, home: Path | None = None, windows: bool | None = None, say=print) -> int:
    env, home = os.environ if env is None else env, home or Path.home()
    windows = (os.name == "nt") if windows is None else windows
    folder, found = choose(env, home, windows)
    if folder is None:
        say(f"the rig command was not installed ({ENV_DIR} is -)")
        return 0
    wanted = files(windows)
    other = [n for n in wanted if (folder / n).exists() and not _ours(folder / n)]
    if other:
        say(f"the rig command was not installed: {folder / other[0]} is a different program, and it was left alone. "
            "Use the long form: python rig/tools/rig <tool>")
        return 1
    try:
        folder.mkdir(parents=True, exist_ok=True)
        for name, (text, eol) in wanted.items():
            (folder / name).write_text(text, encoding="utf-8", newline=eol)
            if name == "rig":
                (folder / name).chmod(0o755)
    except OSError as e:
        say(f"the rig command was not installed: {e}. Use the long form: python rig/tools/rig <tool>")
        return 1
    say(f"installed the rig command in {folder}")
    if found:
        say("use it from any folder of a project that carries a harness: rig status, rig join, rig regen")
        first = shutil.which("rig", path=env.get("PATH"))
        if first and not _same(Path(first).parent, folder):
            say(f"note: your shell finds a different rig first ({first})")
    elif windows:
        say(f"your PATH does not include that folder. Add it once, in PowerShell, then open a new terminal:\n"
            f'  [Environment]::SetEnvironmentVariable("Path", $env:Path + ";{folder}", "User")')
    else:
        say(f"your PATH does not include that folder. Add this line to your shell profile, then open a new terminal:\n"
            f'  export PATH="{folder}:$PATH"')
    return 0


def remove(env: dict | None = None, home: Path | None = None, windows: bool | None = None, say=print) -> int:
    env, home = os.environ if env is None else env, home or Path.home()
    windows = (os.name == "nt") if windows is None else windows
    folder, _ = choose(env, home, windows)
    gone = []
    for name in files(True):
        path = folder / name if folder else None
        if path and path.is_file() and _ours(path):
            path.unlink()
            gone.append(name)
    say(f"removed {', '.join(gone)} from {folder}" if gone else "the rig command is not installed")
    return 0


def where(env: dict | None = None, home: Path | None = None, windows: bool | None = None, say=print) -> int:
    env, home = os.environ if env is None else env, home or Path.home()
    windows = (os.name == "nt") if windows is None else windows
    folder, found = choose(env, home, windows)
    if folder is None or not _ours(folder / "rig"):
        say("the rig command is not installed. Install it: python rig/tools/rig command")
        return 1
    say(f"installed in {folder}; " + ("your shell looks there" if found else "your PATH does not include that folder"))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig command", description=__doc__.split("\n\n")[0])
    ap.add_argument("--where", action="store_true", help="say where it is installed")
    ap.add_argument("--remove", action="store_true", help="remove it")
    a = ap.parse_args(argv)
    return where() if a.where else remove() if a.remove else install()


if __name__ == "__main__":
    sys.exit(main())
