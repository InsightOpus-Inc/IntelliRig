# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Git's own hooks for this clone, written by `rig join` and never committed.

A project that takes IntelliRig as a package commits no hook script. `rig
join` writes `.git/hooks/pre-commit`, `commit-msg` and `pre-push` the way
pre-commit does: each holds the absolute path of the interpreter that has
`intellirig` installed, falls back to a `rig` command on PATH, and otherwise
refuses the commit with the instruction that fixes it. A hook it wrote
carries MARK, so `join` may rewrite it, `leave` may remove it, and the
surface check can tell it from a hook someone else put there.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "gates", "role": "library",
    "summary": "writes, reads and removes the git hooks rig join puts in .git/hooks",
}

MARK = "intellirig-hook: written by rig join"
HOOKS = {"pre-commit": ("intellirig.gates", "gates", ""),
         "commit-msg": ("intellirig.commit_msg", "commit_msg", ' "$1"'),
         # H-20, decision 15.5: the commits being pushed, judged as the check on the server will judge them.
         "pre-push": ("intellirig.gates", "gates", " --pre-push")}


def hooks_dir(root: Path) -> Path:
    """Where git looks for this clone's hooks when core.hooksPath is unset (a worktree's too)."""
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-common-dir"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    common = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else Path(".git")
    return (common if common.is_absolute() else root / common) / "hooks"


def render(name: str, python: str | None = None) -> str:
    module, tool, arg = HOOKS[name]
    py = (python or sys.executable).replace("\\", "/").replace("'", "'\\''")
    return f"""#!/bin/sh
# {MARK}. Not committed: each clone writes its own.
# Rewrite it with `rig join`; remove it with `rig leave`. Add a gate in the gates manifest, never here.
# Is IntelliRig set up here? rig.config.json committed at HEAD, or present in the working tree (H-20,
# decision 13). Decided before the package is looked for, so a removed harness lets commits through even with
# the package uninstalled; a committed one is not switched off by deleting the file in the working tree.
top="$(git rev-parse --show-toplevel 2>/dev/null)"
if ! git cat-file -e HEAD:rig.config.json 2>/dev/null && [ ! -f "$top/rig.config.json" ]; then
  echo "rig: IntelliRig is not set up here (no rig.config.json committed or present); the commit goes through." >&2
  echo "rig: to remove this hook and what else is left of it in this clone, run: rig leave" >&2
  exit 0
fi
INSTALL_PYTHON='{py}'
if [ -f "$INSTALL_PYTHON" ] && "$INSTALL_PYTHON" -c 'import intellirig' >/dev/null 2>&1; then
  exec "$INSTALL_PYTHON" -m {module}{arg}
fi
# Another rig on PATH is used only when it says it is IntelliRig: an older launcher, or a different program, is not.
case "$(rig --version 2>/dev/null)" in
  intellirig\\ *) exec rig {tool}{arg} ;;
esac
echo "rig: IntelliRig is set up here but not installed for this clone (looked for $INSTALL_PYTHON, then an IntelliRig rig on PATH)." >&2
# A personal setup, read with the shell alone (H-23, decision 6): this hook starts nothing but git and IntelliRig.
personal=""
if [ -f "$top/rig.config.json" ]; then
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in *'"mode":"personal"'*|*'"mode": "personal"'*) personal=1 ;; esac
  done < "$top/rig.config.json"
fi
if [ -n "$personal" ]; then
  echo "rig: this is your personal setup: reinstall IntelliRig (uv tool install intellirig), or reinstall it and run rig remove to take the setup out. The commit was not made." >&2
else
  echo "rig: install the project's dev requirements, then run: rig join. If the team removed IntelliRig, pull the default branch instead. The commit was not made." >&2
fi
exit 1
"""


def is_ours(path: Path) -> bool:
    try:
        return path.is_file() and MARK in path.read_text(encoding="utf-8", errors="replace")[:400]
    except OSError:
        return False


def foreign(root: Path) -> list[str]:
    """Hooks in this clone's hooks folder that rig join did not write, and that a hook it writes would replace."""
    d = hooks_dir(root)
    return sorted(n for n in HOOKS if (d / n).is_file() and not is_ours(d / n))


def write(root: Path, python: str | None = None) -> list[Path]:
    d = hooks_dir(root)
    d.mkdir(parents=True, exist_ok=True)
    out = []
    for name in HOOKS:
        p = d / name
        p.write_text(render(name, python), encoding="utf-8", newline="\n")
        try:
            p.chmod(0o755)
        except OSError:
            pass
        out.append(p)
    return out


def remove(root: Path) -> list[str]:
    d, gone = hooks_dir(root), []
    for name in HOOKS:
        if is_ours(d / name):
            (d / name).unlink()
            gone.append(name)
    return gone
