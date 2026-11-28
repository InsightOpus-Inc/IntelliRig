"""The change-log lint: every entry carries its cause, and every strike reaches its rule.

A commit gate. It reads the change log once and checks, for each entry:

  * the annotation grammar (`causal_grammar.check_entry`): a cause from the
    closed list, references that resolve, deferrals that name their constraint
    and category, required tokens present;
  * that no deferral ID is declared twice;
  * that every `pattern:` strike is recorded on the rule it names. The entry's
    date must appear in the rule's `occurrences`. This is what feeds the
    judgment compiler: a counter that is not fed under-reports exactly the
    rules that most need promoting.

Entries dated before `grammar.adopted` are legacy. Their problems are reported
and never fail the commit, so a project can adopt the grammar without rewriting
its history.

    python -m rig.causal_lint            # the gate
    python -m rig.causal_lint --report   # also list legacy problems
"""
from __future__ import annotations

import sys
from pathlib import Path

from . import changelog, config as rig_config, rules as rig_rules
from .causal_grammar import Grammar

RIG = {
    "scope": "harness", "block": "causality", "role": "gate", "fires": ["commit-l1"],
    "reads": ["change-log", "rules"],
    "summary": "every change-log entry carries its causal annotation and every strike reaches its rule",
}


def lint(root: Path, cfg: dict) -> tuple[list[str], list[str]]:
    """(failures, legacy). Each line names its entry."""
    grammar = Grammar(cfg["grammar"])
    rules_dir = root / cfg["paths"]["rules"]
    rule_files = rig_rules.load_all(rules_dir) if rules_dir.is_dir() else {}
    entries = changelog.read(root / cfg["paths"]["change_log"])

    declared: dict[str, str] = {}
    failures: list[str] = []
    legacy: list[str] = []
    adopted = grammar.adopted

    def where(e: dict) -> str:
        return f"{e['date']} (line {e['line']})"

    # Oldest first, so the first declaration of an ID is the real one.
    for e in sorted(entries, key=lambda x: (x["date"], -x["line"])):
        for d in grammar.parse_deferrals(e["text"]):
            if d["id"] not in declared:
                declared[d["id"]] = e["id"]
            elif declared[d["id"]] != e["id"] and (d["kind"] or d["cat"] or d["files"]):
                # A bare [D-...] elsewhere is a mention. One that carries tags is a
                # second declaration, and IDs are never reused.
                failures.append(f"{where(e)}: {d['id']} is declared again; deferral IDs are never reused")

    known_ids = set(declared)
    known_patterns = set(rule_files)
    for e in entries:
        enforced = bool(adopted) and e["date"] >= adopted
        problems = grammar.check_entry(e["date"], e["text"], known_ids, known_patterns, root)
        ann = grammar.parse_annotation(e["text"])
        for pat in (ann or {}).get("pattern", []):
            meta = rule_files.get(pat)
            if meta is None:
                continue                                  # check_entry already named it
            strikes = {str(d)[:10] for d in (meta.get("occurrences") or [])}
            if e["date"] not in strikes:
                problems.append(f"pattern:{pat} is a strike on {e['date']} that the rule does not record: "
                                f"add \"{e['date']}\" to its occurrences")
        (failures if enforced else legacy).extend(f"{where(e)}: {p}" for p in problems)
    return failures, legacy


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--report"]):
        print("usage: python -m rig.causal_lint [--report]")
        return 2
    try:
        root, cfg = rig_config.load()
        failures, legacy = lint(root, cfg)
    except (rig_config.ConfigError, rig_rules.RuleError, ValueError) as e:
        print(f"rig.causal_lint: {e}")
        return 1
    if argv == ["--report"]:
        for line in legacy:
            print(f"legacy: {line}")
    for line in failures:
        print(f"FAIL: {line}")
    if not cfg["grammar"]["adopted"]:
        print("rig.causal_lint: grammar.adopted is not set, so nothing is required yet")
    print(f"rig.causal_lint: {len(failures)} failing, {len(legacy)} legacy")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
