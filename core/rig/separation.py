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

    python -m rig.separation        # the gate

See spec/teams.md.
"""
from __future__ import annotations

import fnmatch
import subprocess
import sys
from pathlib import Path

from . import config as rig_config, plan_gate

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l1"],
    "reads": ["commits", "harness-log"],
    "summary": "a commit changes the harness's machinery or the product, never both; machinery changes are recorded",
}


# Where the agents keep the hooks, settings and skills a harness installs.
AGENT_DIRS = (".claude", ".codex", ".cursor", ".agents")
# Git's own bookkeeping belongs to neither side.
NEUTRAL = (".gitattributes", ".gitignore")


def machinery_globs(cfg: dict) -> list[str]:
    manifest = cfg["paths"]["gates_manifest"]
    hooks_dir = manifest.rsplit("/", 1)[0] if "/" in manifest else ""
    out = [*cfg["registry"]["scope"], manifest, "rig.config.json", cfg["paths"]["surface"],
           f"{cfg['registry']['tools_dir']}/**", *(f"{d}/**" for d in AGENT_DIRS), f"{cfg['paths']['enforcers']}/**", cfg["paths"]["constitution"], *cfg["separation"]["harness"]]
    return out + ([f"{hooks_dir}/**"] if hooks_dir else [])


def is_machinery(path: str, cfg: dict) -> bool:
    p = plan_gate.norm(path)
    return any(fnmatch.fnmatch(p, g) or (g.endswith("/**") and p.startswith(g[:-2])) for g in machinery_globs(cfg))


def problems(staged: list[str], log_added: str, cfg: dict, first_commit: bool = False) -> list[str]:
    machinery = sorted(p for p in staged if is_machinery(p, cfg))
    product = sorted(p for p in staged if plan_gate.is_code(p, cfg) and not is_machinery(p, cfg)
                     and plan_gate.norm(p) not in NEUTRAL)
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
        print(f"rig.separation: {e}")
        return 1
    if not cfg["separation"]["enforce"]:
        print("rig.separation: not enforced (config separation.enforce is false)")
        return 0
    staged = [n for n in _run(root, "diff", "--cached", "--name-only").splitlines() if n.strip()]
    diff = _run(root, "diff", "--cached", "--", cfg["paths"]["harness_log"])
    added = "\n".join(ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++"))
    first = not _run(root, "rev-parse", "--verify", "-q", "HEAD").strip()
    found = problems(staged, added, cfg, first)
    for p in found:
        print(f"FAIL: {p}")
    if not found:
        print("rig.separation: harness and product changes are apart")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
