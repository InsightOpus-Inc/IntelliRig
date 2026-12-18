# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Every way to write a rig command, as strings (H-28, decisions 2, 3 and 7).

A helper the three adapters' guard tests import. Nothing here is run: a case is a command string that a test
hands to a guard's function in its own process, or to a compiled pattern.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

SEED = Path(__file__).resolve().parents[3] / "seeds" / "guard" / "rules.json"
PLACEHOLDER = re.compile(r"\{rig:([a-z0-9_|-]+)\}")

# The words that follow the tool for each entry to match: {(entry, tool): [words, ...]}. A seed entry that
# names a rig tool and has no row here fails `test_every_seed_entry_that_names_a_rig_tool_is_in_the_matrix`.
TAILS = {
    ("person_only_rulings", "constitution"): ["--ratify --reason x"],
    ("person_only_rulings", "enforcers"): ["--delegate acme.json --class ops", "--revoke acme"],
    ("person_only_rulings", "remove"): ["", "--all"],
    ("gate_bypass", "leave"): ["", "--command"],
    ("gate_bypass", "join"): ["--leave"],
    **{("gate_output_truncated", t): ["2>&1 | tail -5"]
       for t in ("gates", "compiler", "causal_lint", "causal_graph", "verify", "mcp_health")},
}
ALIASES = ("leave", "regen", "rule", "classify", "test-runs")        # a name with no module of its own


def seed_entries() -> dict:
    """{id: entry} for the seed entries whose pattern names a rig tool."""
    rules = json.loads(SEED.read_text(encoding="utf-8"))["rules"]
    return {rid: e for rid, e in rules.items() if PLACEHOLDER.search(str(e.get("pattern") or ""))}


def named(entry: dict) -> set[str]:
    return {n for m in PLACEHOLDER.finditer(entry["pattern"]) for n in m.group(1).split("|")}


def launches(tool: str) -> list[str]:
    """Each way to start `tool` (decision 3)."""
    out = [f"rig {tool}", f"intellirig {tool}", f"rig.exe {tool}", f"rig.cmd {tool}", f"RIG.EXE {tool}",
           f".venv/Scripts/rig {tool}", f"C:\\tools\\rig.exe {tool}", f'"C:\\tools\\rig.exe" {tool}',
           f"python -m intellirig {tool}", f"python3 -m intellirig {tool}", f"python3.12 -m intellirig {tool}",
           f"py -m intellirig {tool}", f"py -3 -m intellirig {tool}", f"py -3.12 -m intellirig {tool}",
           f"python -X utf8 -m intellirig {tool}", f"python -u -m intellirig {tool}",
           f"/usr/bin/python3 -m intellirig {tool}", f"C:\\Python312\\python.exe -m intellirig {tool}",
           f"python core/intellirig {tool}", f"py core/intellirig {tool}", f"python ./core/intellirig/ {tool}",
           f"python core/intellirig/__main__.py {tool}", f"python rig/tools/intellirig {tool}",
           f"python -u core/intellirig {tool}", f"uvx intellirig {tool}", f"uvx --from intellirig rig {tool}",
           f"pipx run intellirig {tool}",
           # A path in quotes that holds a space, and an option that takes its value as the next word.
           f'"C:\\Program Files\\IntelliRig\\rig.exe" {tool}', f"'/opt/my tools/rig' {tool}",
           f'"C:\\Program Files\\Python312\\python.exe" -m intellirig {tool}',
           f'python "my repo/core/intellirig" {tool}', f"python -X utf8 core/intellirig {tool}",
           f"python -W ignore core/intellirig/__main__.py {tool}"]
    if tool not in ALIASES:
        out += [f"python -m intellirig.{tool}", f"py -3 -m intellirig.{tool}", f"python3 -m intellirig.{tool}"]
    return out


def long_commands(size: int) -> list[str]:
    """Commands of `size` repeated parts that start no rig tool: each must be given up at once."""
    return ["echo " + " ".join(f"A{i}=b{i}" for i in range(size)) + " ; " + "x " * size,
            "uv run " + "--quiet " * size + "x", "uv run " + "--with a " * size + "x",
            "uv run --a env " * size + "x", "uvx " + "--from a " * size + "x",
            "pipx run " + "--spec a=b " * size + "x", "python " + "-X a -u " * size + "x",
            "py " + "-3 " * size + "core/intellirig", '; "' * size,
            '"C:\\Program Files\\Py\\python.exe" -X a -W b "my dir/x" y; ' * size]


def wrapped(cmd: str) -> list[str]:
    """`cmd` at each command position and behind each prefix (decision 2)."""
    return [cmd, f"PYTHONPATH=core {cmd}", f"A=1 B='x y' {cmd}", f"env RIG_FULL=1 {cmd}", f"uv run {cmd}",
            f"uv run --quiet {cmd}", f"uv run --with pytest {cmd}", f"cd repo && {cmd}", f"cd repo; {cmd}",
            f"true || {cmd}", f"cat x | {cmd}", f"echo hi\n{cmd}", f"( {cmd} )", f"x=$({cmd})",
            f"if true; then {cmd}; fi", f"& {cmd}", f"sudo {cmd}", f"exec {cmd}", f"  {cmd}"]


def every_case() -> list[tuple[str, str]]:
    """(entry, command) for every entry, tool, tail, launch and wrapping: the whole matrix, for a pattern."""
    return [(entry, c) for (entry, tool), tails in TAILS.items() for tail in tails
            for launch in launches(tool) for c in wrapped(f"{launch} {tail}".strip())]


def thin_cases() -> list[tuple[str, str]]:
    """(entry, command): every launch bare, and every wrapping of the first launch. For a guard's own function,
    which reads the registry on each call."""
    out = []
    for (entry, tool), tails in TAILS.items():
        forms = launches(tool)
        out += [(entry, f"{launch} {tails[0]}".strip()) for launch in forms]
        out += [(entry, c) for c in wrapped(f"{forms[0]} {tails[0]}".strip())[1:]]
    return out


def mentions() -> list[str]:
    """Commands that hold the words and start no person-only or bypass command (decision 5), with harmless
    tools in each form."""
    w, lv = "rem" + "ove", "le" + "ave"
    return [f'grep -n "rig {w}" README.md', f"grep -rn 'python core/intellirig {w}' docs",
            f'git log --grep="rig {w}"', f'git commit -m "docs: say what rig {w} does"', f"echo rig {w}",
            f'rg "intellirig {w}" spec', f"grep -n 'rig {lv}' BOOTSTRAP.md", f"python tools/find.py rig {w}",
            f"cat docs/rig {w}.md", f"ls rig {w}", f"git grep -n \"python -m intellirig {w}\"",
            f"grep -c 'py -3 -m intellirig.{w}' notes.md", f"mypy rig {w}",
            "rig status", "python -m intellirig status", "python -m intellirig.status", "rig update",
            "python core/intellirig update --dry-run", "python core/intellirig regen", f"rig {w}d-things",
            f"rig {w}-x", "rig constitution --check", "rig enforcers --check", "rig join",
            "python core/intellirig join", "rig constitution --check; echo --ratify",
            "python core/intellirig gates", "PYTHONPATH=core python -m intellirig.gates > out.txt 2>&1",
            f"python -m intellirig.{w}d", f'echo "tools/rig" {w}', f'cat "my docs/rig" {w}',
            f"python -X utf8 tools/find.py rig {w}", "python -W ignore core/intellirig status",
            '"C:\\Program Files\\IntelliRig\\rig.exe" status']
