#!/usr/bin/env python3
# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Can a harness be bootstrapped on this machine? Run this first.

    python preflight.py            # every check, and what to install for each one that fails
    python preflight.py --json     # the same, for an agent to read

Standard library only, so it runs before anything is installed. It checks and
reports; it installs nothing. Exit 0 when every required item is present.

It also reports `python_command`: the name by which a suitable interpreter is
reached on this machine (`python`, `python3` or `py`). The installer writes
that name into the files that start the harness's servers, so use the one
this prints.
"""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MINIMUM = (3, 10)
CANDIDATES = ("python", "python3", "py")
_PROBE = "import sys; print('%d.%d.%d' % sys.version_info[:3])"
_SHELLCHECK = ("import os, shutil, sys, sysconfig; d = sysconfig.get_path('scripts'); "
               "p = shutil.which('shellcheck') or next((os.path.join(d, n) for n in ('shellcheck.exe', 'shellcheck') "
               "if os.path.isfile(os.path.join(d, n))), ''); print(p); sys.exit(0 if p else 1)")


def os_key() -> str:
    return {"Windows": "windows", "Darwin": "macos"}.get(platform.system(), "linux")


def _run(cmd: list[str]) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30, stdin=subprocess.DEVNULL)
        return r.returncode, (r.stdout or r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def interpreter(name: str) -> tuple[int, ...] | None:
    """The version behind a command name, or None. A name can exist and not
    work: on Windows `python3` is often a stub that opens the app store."""
    path = shutil.which(name)
    if not path:
        return None
    # Run the file a shell would run. Given a bare name, Windows looks first in
    # the folder of the interpreter running this script, so `python` would
    # always seem to work, whatever the person's terminal would start.
    code, out = _run([path, "-c", _PROBE])
    try:
        return tuple(int(x) for x in out.split(".")) if code == 0 else None
    except ValueError:
        return None


def python_command() -> tuple[str | None, dict]:
    found = {name: interpreter(name) for name in CANDIDATES}
    good = [n for n in CANDIDATES if found[n] and found[n] >= MINIMUM]
    return (good[0] if good else None), {n: ".".join(map(str, v)) if v else None for n, v in found.items()}


def hints() -> dict:
    doc = json.loads((HERE / "prerequisites.json").read_text(encoding="utf-8"))
    return {p["name"]: p for p in doc["required"] + doc["optional"]}


def install_line(item: dict, py: str | None) -> str:
    line = item["install"].get("any") or item["install"].get(os_key(), "")
    return line.replace("<python>", py or "python").replace("<source>", str(HERE))


def check(target: Path | None = None) -> dict:
    h, rows = hints(), []
    py, seen = python_command()

    def row(name: str, ok: bool, detail: str, required: bool = True) -> None:
        rows.append({"name": name, "ok": ok, "required": required, "detail": detail,
                     "install": "" if ok else install_line(h[name], py) if name in h else ""})

    code, out = _run(["git", "--version"])
    row("git", code == 0, out if code == 0 else "not found")
    row("python", py is not None,
        f"`{py}` is {seen[py]}" if py else f"no interpreter at {'.'.join(map(str, MINIMUM))} or later "
        f"(found: {', '.join(f'{n}={v}' for n, v in seen.items() if v) or 'none'})")
    if py:
        exe = shutil.which(py) or py
        code, _ = _run([exe, "-c", "import yaml"])
        row("PyYAML", code == 0, "importable" if code == 0 else f"`{py}` cannot import yaml")
        code, _ = _run([exe, "-m", "pytest", "--version"])
        row("pytest", code == 0, "available" if code == 0 else "not installed", required=False)
        # H-27: looked for where the script check looks, on PATH and then beside that Python.
        code, where = _run([exe, "-c", _SHELLCHECK])
        row("ShellCheck", code == 0, where if code == 0 else "not found on PATH or beside that Python: the session "
            "guard refuses a script run or a recursive delete until it is installed", required=False)
    else:
        row("PyYAML", False, "needs python first")
    if target is not None:
        code, _ = _run(["git", "-C", str(target), "rev-parse", "--git-dir"])
        rows.append({"name": "target", "ok": True, "required": False, "install": "",
                     "detail": "a git repository" if code == 0 else "not a git repository yet; the installer runs git init"})
        if (target / "rig.config.json").exists():
            rows.append({"name": "target", "ok": False, "required": True, "install": "",
                         "detail": "rig.config.json exists: a harness is already installed. See Updating in BOOTSTRAP.md"})
    return {"ready": all(r["ok"] for r in rows if r["required"]), "python_command": py, "os": os_key(),
            "source": str(HERE), "checks": rows}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--target", help="the repository the harness will be installed into")
    a = ap.parse_args(argv)
    res = check(Path(a.target).resolve() if a.target else None)
    if a.json:
        print(json.dumps(res, indent=1))
        return 0 if res["ready"] else 1
    for r in res["checks"]:
        verdict = "ok" if r["ok"] else "MISSING" if r["required"] else "optional"
        print(f"{verdict:<9} {r['name']:<8} {r['detail']}")
        if r["install"]:
            print(f"          install: {r['install']}")
    print(f"python command: {res['python_command'] or 'none found'}")
    print("ready to bootstrap" if res["ready"] else "not ready: install what is marked MISSING, then run this again")
    return 0 if res["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
