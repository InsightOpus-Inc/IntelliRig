# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The IntelliRig version a project requires, checked against the one running.

A project's `rig.config.json` names the version it was set up for, as a
requirement in the form a package manager reads: `"requires":
["intellirig==0.11.0", ...]` (a bare string is the same as a list of one).
The project's own manifest (its dev dependency group, requirements-dev.txt,
mise.toml) installs that version; the config says which one it is, so a
member running another version is stopped with the command that fixes it,
the way pre-commit checks `minimum_pre_commit_version`.

Only the specifier operators a pin needs are read: ==, !=, >=, <=, >, <, ~=,
comma-separated. Versions compare by their numeric release parts.
"""
from __future__ import annotations

import re

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "the IntelliRig version a project requires, checked against the running package",
}

NAME = "intellirig"
_REQ = re.compile(r"^\s*intellirig\s*(?P<spec>(?:[<>=!~]=?\s*[\w.*+-]+\s*,?\s*)*)$", re.I)
_CLAUSE = re.compile(r"(?P<op>~=|==|!=|>=|<=|>|<)\s*(?P<ver>[\w.*+-]+)")


def package_requirements(requires) -> list[str]:
    """The `intellirig...` strings among a config's `requires`."""
    items = [requires] if isinstance(requires, str) else requires if isinstance(requires, list) else []
    return [x for x in items if isinstance(x, str) and _REQ.match(x)]


def is_package_requirement(item) -> bool:
    return isinstance(item, str) and bool(_REQ.match(item))


def _release(v: str) -> tuple[int, ...]:
    out = []
    for part in v.split("+")[0].split("."):
        m = re.match(r"\d+", part)
        if not m:
            break
        out.append(int(m.group()))
    return tuple(out)


def newer(a: str, b: str) -> bool:
    """Is version a a later release than version b? (H-30, decision 2)"""
    x, y = _pad(_release(a), _release(b))
    return x > y


def _pad(a: tuple, b: tuple) -> tuple[tuple, tuple]:
    n = max(len(a), len(b))
    return a + (0,) * (n - len(a)), b + (0,) * (n - len(b))


def satisfies(version: str, spec: str) -> bool:
    """Does `version` meet every clause of `spec` (e.g. "==0.11.0", ">=0.11,<0.12")?"""
    have = _release(version)
    for m in _CLAUSE.finditer(spec):
        op, want = m.group("op"), m.group("ver")
        if op in ("==", "!=") and want.endswith(".*"):
            prefix = _release(want[:-2])
            hit = have[:len(prefix)] == prefix
            if hit != (op == "=="):
                return False
            continue
        a, b = _pad(have, _release(want))
        ok = {"==": a == b, "!=": a != b, ">=": a >= b, "<=": a <= b, ">": a > b, "<": a < b}.get(op)
        if op == "~=":
            w = _release(want)
            ok = a >= b and have[:max(len(w) - 1, 1)] == w[:max(len(w) - 1, 1)]
        if not ok:
            return False
    return True


def problem(requires, version: str) -> str | None:
    """None when the running version meets the project's requirement; else what to do, in one sentence."""
    for req in package_requirements(requires):
        spec = _REQ.match(req).group("spec").strip()
        if spec and not satisfies(version, spec):
            return (f"this project requires {req.replace(' ', '')} and IntelliRig {version} is running. Install "
                    f"the project's dev requirements (or: pip install \"{req.replace(' ', '')}\"), then run rig join")
    return None


def behind(requires, version: str) -> bool:
    """Does the project require a version older than the one running: its unmet requirement names only versions
    below it? Then `rig update` is what brings the project up (H-12, Amendment 5)."""
    for req in package_requirements(requires):
        spec = _REQ.match(req).group("spec").strip()
        if spec and not satisfies(version, spec):
            named = [m.group("ver") for m in _CLAUSE.finditer(spec)]
            return bool(named) and all(_pad(_release(n.rstrip(".*")), _release(version))[0]
                                       < _pad(_release(n.rstrip(".*")), _release(version))[1] for n in named)
    return False
