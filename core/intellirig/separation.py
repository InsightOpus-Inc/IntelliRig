# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Harness changes and product changes do not share a commit.

A project that carries a harness has two kinds of change. One changes what
the product does. The other changes how the work is checked: a gate, a hook,
a setting of the harness, what its files may consist of. Mixed in one commit,
a weakened check rides in beside the feature it would have caught, and review
of the feature does not look at it.

  machinery   the harness's tools, hooks, gates manifest, settings and
              declared surface
  product     everything else that counts as code

A commit that stages both is refused. A commit that stages machinery must
also stage a new entry in the harness log, so every change to how the work
is checked has a recorded cause.

Rules and generated records are neither. A rule compiled because of a product
change travels with that change, and so do the stores regenerated from it.

    python -m intellirig.separation        # the gate

See spec/teams.md.
"""
from __future__ import annotations

import fnmatch
import re
import subprocess
import sys
from pathlib import Path

from . import config as rig_config, plan_gate, workflow

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l1"],
    "reads": ["commits", "harness-log"],
    "summary": "a commit changes the harness's machinery or the product, never both; machinery changes are recorded",
}


# Where the agents keep the hooks, settings and skills a harness installs.
AGENT_DIRS = (".claude", ".codex", ".cursor", ".agents")
# Where an install from before IntelliRig was a package copied its code. Removing or changing what is
# left there is a change to the harness, whatever the configuration now says.
LEGACY_MACHINERY = ("rig/tools/**", ".githooks/pre-commit", ".githooks/commit-msg")
# A pack's settings decide how its gates judge: a change to them is a change to the harness, from the commit
# that switches the pack on, whose config does not name the pack yet.
PACK_SETTINGS = ("rig/supply-chain.json",)
# Git's own bookkeeping belongs to neither side.
NEUTRAL = (".gitattributes", ".gitignore")


def machinery_globs(cfg: dict) -> list[str]:
    manifest = cfg["paths"]["gates_manifest"]
    hooks_dir = manifest.rsplit("/", 1)[0] if "/" in manifest else ""
    out = [*cfg["registry"]["scope"], manifest, "rig.config.json", cfg["paths"]["surface"],
           *([f"{cfg['registry']['tools_dir']}/**"] if cfg["registry"]["tools_dir"] else []), cfg["registry"]["guard_rules"],
           *(f"{d}/**" for d in AGENT_DIRS), f"{cfg['paths']['enforcers']}/**", cfg["paths"]["constitution"], *cfg["separation"]["harness"],
           # The imported seeds and the project's choices about them (H-12, decision 6): changed by the owner's commit.
           "rig/seeds/**", "rig/seed-choices.json",
           # The CI workflow that runs the gates on the server (H-20, decision 12) is the harness's.
           workflow.PATH]
    return out + ([f"{hooks_dir}/**"] if hooks_dir else []) + list(LEGACY_MACHINERY) + list(PACK_SETTINGS)


def is_machinery(path: str, cfg: dict) -> bool:
    p = plan_gate.norm(path)
    return any(fnmatch.fnmatch(p, g) or (g.endswith("/**") and p.startswith(g[:-2])) for g in machinery_globs(cfg))


# Where a project declares that it requires IntelliRig. A change to one of these that touches only that
# declaration is a change to the harness, not to the product.
REQUIREMENT_FILES = ("pyproject.toml", "mise.toml", ".mise.toml")
_REQUIREMENT_LINE = re.compile(r"intellirig|^\s*$|^\s*\[(?:dependency-groups|tool\.uv|tools)\]\s*$|find-links", re.I)


_REQUIREMENT_ITEM = re.compile(r'"intellirig\b[^"]*"', re.I)


def _without_item(line: str) -> set[str]:
    """The line with one IntelliRig item taken out, with the comma and spaces that joined it to a neighbour."""
    out = set()
    for m in _REQUIREMENT_ITEM.finditer(line):
        head, tail = line[:m.start()], line[m.end():]
        out.add(head + re.sub(r"^\s*,[ \t]*", "", tail, count=1))           # the item and the comma after it
        out.add(re.sub(r",[ \t]*$", "", head, count=1) + tail)              # the comma before it and the item
        out.add(head + tail)                                                # the item alone: `[x]` to `[]`
    return out


def requirement_only(diff: str) -> bool:
    """True when every line a manifest's staged diff adds or removes is the IntelliRig requirement or its setting.
    A removed line and an added line are the requirement's when the added one is the removed one with one IntelliRig
    item taken out (H-30, Amendment 1): a `dev` list on one line loses the requirement and keeps the rest."""
    lines = [ln for ln in diff.splitlines() if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
    if not lines:
        return False
    removed = [ln[1:] for ln in lines if ln[0] == "-"]
    for added in (ln[1:] for ln in lines if ln[0] == "+"):
        if _REQUIREMENT_LINE.search(added):
            continue
        pair = next((r for r in removed if added in _without_item(r)), None)
        if pair is None:
            return False
        removed.remove(pair)
    return all(_REQUIREMENT_LINE.search(ln) for ln in removed)


def is_requirement_file(path: str) -> bool:
    name = plan_gate.norm(path)
    return name in REQUIREMENT_FILES or (name.startswith("requirements") and name.endswith(".txt") and "/" not in name)


def problems(staged: list[str], log_added: str, cfg: dict, first_commit: bool = False,
             declared: frozenset = frozenset()) -> list[str]:
    """`declared`: staged manifests whose only change is the IntelliRig requirement, which count as machinery."""
    machinery = sorted(p for p in staged if is_machinery(p, cfg) or p in declared)
    product = sorted(p for p in staged if plan_gate.is_code(p, cfg) and not is_machinery(p, cfg)
                     and p not in declared and plan_gate.norm(p) not in NEUTRAL)
    if first_commit or not machinery:
        return []
    show = lambda xs: ", ".join(xs[:3]) + (f" (+{len(xs) - 3} more)" if len(xs) > 3 else "")       # noqa: E731
    out = []
    if product:
        out.append(f"this commit changes the harness ({show(machinery)}) and the product ({show(product)}). "
                   "Commit them separately, the harness change first, so each is reviewed for what it is")
    if not log_added.strip():
        out.append(f"the harness changed ({show(machinery)}) with no new entry in {cfg['paths']['harness_log']}. "
                   "Record what changed in how the work is checked, and why")
    return out


def _run(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else ""


def main() -> int:
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.separation: {e}")
        return 1
    if not cfg["separation"]["enforce"]:
        print("intellirig.separation: not enforced (config separation.enforce is false)")
        return 0
    staged = [n for n in _run(root, "diff", "--cached", "--name-only").splitlines() if n.strip()]
    diff = _run(root, "diff", "--cached", "--", cfg["paths"]["harness_log"])
    added = "\n".join(ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++"))
    first = not _run(root, "rev-parse", "--verify", "-q", "HEAD").strip()
    declared = frozenset(p for p in staged if is_requirement_file(p)
                         and requirement_only(_run(root, "diff", "--cached", "-U0", "--", p)))
    found = problems(staged, added, cfg, first, declared)
    for p in found:
        print(f"FAIL: {p}")
    if not found:
        print("intellirig.separation: harness and product changes are apart")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
