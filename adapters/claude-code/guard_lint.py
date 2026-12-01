# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The guard's registry and the rule files agree, in both directions.

A commit gate. A guard entry that names no rule enforces something nobody wrote
down; a rule that claims a hook which does not exist is enforced by nothing.
Neither side can rot silently.

    python .claude/hooks/guard_lint.py

  * every entry in guard-rules.json is well formed and names an existing rule
  * every rule whose enforcement.kind is `hook` has a ref of the form
    `guard:<id>` naming an entry here, and that entry names the rule back
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rig_guard                                          # noqa: E402

RIG = {
    "scope": "harness", "block": "session", "role": "gate", "fires": ["commit-l1"],
    "reads": ["guard-rules", "rules"],
    "summary": "every guard entry names a rule, and every rule claiming a hook names a guard entry",
}

_FRONT = re.compile(r"^---\n(.*?)\n---", re.S)
_KIND = re.compile(r"^\s*kind:\s*\"?(\w+)\"?\s*$", re.M)
_REF = re.compile(r"^\s*ref:\s*\"?guard:([\w-]+)\"?\s*$", re.M)


def rule_claims(rules_dir: Path) -> dict[str, tuple[str | None, str | None]]:
    """{rule name: (enforcement kind, guard id it names)}. Read with patterns,
    so this file needs nothing beyond the standard library."""
    out = {}
    for path in sorted(rules_dir.rglob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        m = _FRONT.match(path.read_text(encoding="utf-8"))
        front = m.group(1) if m else ""
        enf = front.split("enforcement:", 1)[1] if "enforcement:" in front else ""
        enf = re.split(r"^\S", enf, maxsplit=1, flags=re.M)[0]          # the indented block only
        kind, ref = _KIND.search(enf), _REF.search(enf)
        out[path.stem] = (kind.group(1) if kind else None, ref.group(1) if ref else None)
    return out


def lint(registry_path: Path, rules_dir: Path) -> list[str]:
    try:
        registry = rig_guard.load_registry(registry_path)
    except rig_guard.RegistryError as e:
        return [str(e)]
    claims = rule_claims(rules_dir) if rules_dir.is_dir() else {}
    out = [f"guard entry {rid} names rule `{e['rule']}`, which is not in {rules_dir.name}/"
           for rid, e in registry.items() if e["rule"] not in claims]
    for rule, (kind, ref) in sorted(claims.items()):
        if kind != "hook":
            continue
        if ref is None:
            out.append(f"rule {rule} claims a hook; its enforcement.ref must be `guard:<id>`")
        elif ref not in registry:
            out.append(f"rule {rule} names guard entry `{ref}`, which does not exist")
        elif registry[ref]["rule"] != rule:
            out.append(f"rule {rule} names guard entry `{ref}`, which enforces `{registry[ref]['rule']}`")
    return out


def main() -> int:
    root = rig_guard.repo_root()
    rules_dir = root / "rig" / "rules"
    cfg = root / "rig.config.json"
    if cfg.is_file():
        try:
            rules_dir = root / (json.loads(cfg.read_text(encoding="utf-8")).get("paths") or {}).get("rules", "rig/rules")
        except (json.JSONDecodeError, AttributeError):
            pass
    problems = lint(rig_guard.REGISTRY, rules_dir)
    for p in problems:
        print(f"guard lint: {p}")
    if not problems:
        print(f"guard lint: {len(rig_guard.load_registry())} entries, each naming a rule")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
