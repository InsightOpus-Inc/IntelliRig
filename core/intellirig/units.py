# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""How units of work are numbered, and what the next number is.

    rig units            # the last unit of each kind, and the next numbers
    rig units --json

Two sequences, kept apart because the two kinds of change are kept apart.

  Product work    <Unit> MAJOR.MINOR[.PATCH]     Phase 3.2, Phase 3.2.1
                  MINOR  the next unit of planned work
                  PATCH  a fix or a follow-up to a unit already shipped
                  MAJOR  a new stage of the product; the owner says when
  Harness work    H-N                            H-1 is the bootstrap, H-2 the first change after it

`<Unit>` is the project's word for a unit of work (config `work_unit`). The
number goes in the plan's file name (`phase-3.2-plan.md`, `H-7-plan.md`), in
its title, in the log entry's title, and in every commit of the work.

A number is never reused and never renumbered: the record refers to it.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from . import changelog, config as rig_config

RIG = {
    "scope": "harness", "block": "artifacts", "role": "tool", "fires": ["plan", "on-demand"],
    "reads": ["change-log", "plans", "git-history"],
    "summary": "how units of work are numbered (Phase 3.2.1 for the product, H-7 for the harness) and what the next number is",
}

HARNESS = re.compile(r"\bH-(\d+)\b")


def product_rx(cfg: dict) -> re.Pattern:
    return re.compile(rf"\b{re.escape(cfg['work_unit'])}[ -](\d+)\.(\d+)(?:\.(\d+))?\b", re.I)


def seen(root: Path, cfg: dict) -> tuple[list[tuple[int, ...]], list[int]]:
    """(every product unit number on the record, every harness number), sorted."""
    texts = [e["title"] for e in changelog.read_all(root, cfg)]
    plans = root / cfg["paths"]["plans"]
    texts += [p.stem for p in plans.glob("*.md")] if plans.is_dir() else []
    try:
        r = subprocess.run(["git", "-C", str(root), "log", "--format=%s", "-n", "2000"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        texts += r.stdout.splitlines() if r.returncode == 0 else []
    except OSError:
        pass
    rx = product_rx(cfg)
    product = {tuple(int(x) for x in m.groups() if x is not None) for t in texts for m in rx.finditer(t)}
    harness = {int(m.group(1)) for t in texts for m in HARNESS.finditer(t)}
    return sorted(product, key=lambda v: (v + (0,))[:3]), sorted(harness)


def subject_unit(subject: str, cfg: dict) -> str | None:
    """The unit a commit subject starts with (H-17, decision 1): `H-7: ...` gives `H-7`, `Phase 3.2: ...` gives
    `Phase 3.2`. A unit named later in the subject is not the commit's unit. The one parser for the commit-msg
    gate, the scorecard and the plan gate."""
    s = subject.strip()
    m = re.match(r"H-(\d+):\s", s + " ")
    if m:
        return f"H-{m.group(1)}"
    m = re.match(rf"{re.escape(cfg['work_unit'])}[ -](\d+)\.(\d+)(?:\.(\d+))?:\s", s + " ", re.I)
    return label(cfg, tuple(int(x) for x in m.groups() if x is not None)) if m else None


def label(cfg: dict, version: tuple[int, ...]) -> str:
    return f"{cfg['work_unit'].capitalize()} {'.'.join(map(str, version))}"


def next_numbers(root: Path, cfg: dict) -> dict:
    product, harness = seen(root, cfg)
    last = product[-1] if product else None
    major, minor = (last[0], last[1]) if last else (1, -1)
    patch = last[2] if last and len(last) > 2 else 0
    return {"work_unit": cfg["work_unit"],
            "last_product": label(cfg, last) if last else None,
            "next_unit": label(cfg, (major, minor + 1)),
            "next_fix": label(cfg, (major, minor, patch + 1)) if last else None,
            "next_major": label(cfg, (major + 1, 0)) if last else None,
            "last_harness": f"H-{harness[-1]}" if harness else None,
            "next_harness": f"H-{(harness[-1] if harness else 0) + 1}"}


def plan_name(unit: str) -> str:
    """`Phase 3.2.1` -> `phase-3.2.1-plan.md`; `H-7` -> `H-7-plan.md`."""
    return (unit if unit.startswith("H-") else unit.lower().replace(" ", "-")) + "-plan.md"


def render(n: dict) -> str:
    unit = n["work_unit"].capitalize()
    out = [f"product work   last: {n['last_product'] or 'none yet'}",
           f"               next unit of work:            {n['next_unit']}   (plan file: {plan_name(n['next_unit'])})"]
    if n["next_fix"]:
        out += [f"               a fix to {n['last_product']}:  {n['next_fix']}",
                f"               a new stage, on the owner's word: {n['next_major']}"]
    out += [f"harness work   last: {n['last_harness'] or 'none yet'}",
            f"               next change to the harness:   {n['next_harness']}   (plan file: {plan_name(n['next_harness'])})", "",
            f"{unit} MAJOR.MINOR[.PATCH] for the product; H-N for the harness. The number goes in the plan's file name and title,",
            "the log entry's title, and every commit of the work. A number is never reused."]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig units", description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.units: {e}")
        return 1
    n = next_numbers(root, cfg)
    print(json.dumps(n, indent=2) if a.json else render(n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
