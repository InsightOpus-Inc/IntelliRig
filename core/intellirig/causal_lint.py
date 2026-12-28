# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The change-log lint: every entry carries its cause, and every strike reaches its rule.

A commit gate. It reads the change log once and checks, for each entry:

  * the annotation grammar (`causal_grammar.check_entry`): a cause from the
    closed list, references that resolve, deferrals that name their constraint
    and category, required tokens present;
  * that no deferral ID is declared twice;
  * that every `pattern:` strike is recorded on the rule it names. The entry's
    date must appear in the rule's `occurrences`. This is what feeds the
    judgment compiler: a counter that is not fed under-reports exactly the
    rules that most need promoting;
  * from `grammar.lookup_from`, that the entry's `audit:` record holds the
    do-not-repeat lookup written by `rig lookup --write`, covering every file
    the entry names, with every rule it surfaced answered.

Entries dated before `grammar.adopted` are legacy. Their problems are reported
and never fail the commit, so a project can adopt the grammar without rewriting
its history.

    python -m intellirig.causal_lint            # the gate
    python -m intellirig.causal_lint --report   # also list legacy problems
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from . import changelog, config as rig_config, moves, rules as rig_rules
from .causal_grammar import Grammar

RIG = {
    "scope": "harness", "block": "causality", "role": "gate", "fires": ["commit-l1"],
    "reads": ["change-log", "rules"],
    "summary": "every change-log entry carries its causal annotation and every strike reaches its rule",
}


def lint(root: Path, cfg: dict) -> tuple[list[str], list[str]]:
    """(failures, legacy). Each line names its entry."""
    grammar = Grammar(cfg["grammar"])
    grammar.moves = moves.current(root, cfg)
    rule_files = rig_rules.load_all(rig_config.rule_folders(root, cfg), everything=True)   # what the record may name
    entries = changelog.read_all(root, cfg)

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
    # A rule retired by a recorded ruling (forgotten:<name>) is still a rule the record may name. The entries
    # that struck it were true when written; deleting its file must not make them fail from then on.
    from . import memory
    # A rule renamed by `rig seeds rename-local` lists its former names: an entry that struck it under the old
    # name still reaches it (H-12, decision 6).
    formerly = rig_rules.former_names(rule_files)
    known_patterns = set(rule_files) | memory.retired(root, cfg) | set(formerly)
    for e in entries:
        enforced = bool(adopted) and e["date"] >= adopted
        problems = grammar.check_entry(e["date"], e["text"], known_ids, known_patterns, root)
        ann = grammar.parse_annotation(e["text"])
        for pat in (ann or {}).get("pattern", []):
            meta = rule_files.get(pat) or rule_files.get(formerly.get(pat, ""))
            if meta is None:
                continue                                  # check_entry already named it
            strikes = {str(d)[:10] for d in (meta.get("occurrences") or [])}
            if e["date"] not in strikes:
                if meta.get("source") == "seed":         # the seed is never edited: the strike goes to an overlay
                    src, ver = str(meta.get("seed")).split("@", 1)
                    place = (f"in an overlay of the seed rule, {cfg['paths']['rules']}/{pat}.md with "
                             f"`extends: {src}/{pat}@{ver}` and `occurrences: [\"{e['date']}\"]`")
                elif meta.get("source") == "overlay":
                    place = f"to the occurrences in its overlay, {meta.get('overlay')}"
                else:
                    place = "to its occurrences"
                problems.append(f"pattern:{pat} is a strike on {e['date']} that the rule does not record: "
                                f"add \"{e['date']}\" {place}")
        # A plan is closed by the `plan:` token, not by naming its file in the prose. An entry that names
        # one and does not cite it leaves the plan open, and an open approved plan goes on allowing code.
        # A plan whose approval the entry overturns is named in `overturns:`, at its place inside the annotation's
        # brackets, and that is not naming it in the text: the plan an entry overturns may be another than the one
        # it cites (H-39, decision 3). The same path anywhere else in the entry is still refused.
        cited = (ann or {}).get("plan")
        overturned = grammar.overturns_spans(e["text"]) if ann else []
        for m in re.finditer(re.escape(cfg["paths"]["plans"]) + r"/[\w.-]+\.md", e["text"]):
            if any(a <= m.start() and m.end() <= b for a, b in overturned):
                continue
            if m.group(0) != cited and (root / m.group(0)).is_file():
                problems.append(f"names {m.group(0)} in its text without citing it. Put plan:{m.group(0)} inside the "
                                "annotation's brackets: citing a plan is what closes it")
                break
        (failures if enforced else legacy).extend(f"{where(e)}: {p}" for p in problems)
        lookup_from = cfg["grammar"].get("lookup_from")
        # A unit of work releases through the change log; the harness log holds what `rig init` and `rig update`
        # write, which no lookup precedes.
        if lookup_from and e["date"] >= lookup_from and e.get("log") == "product":
            failures.extend(f"{where(e)}: {p}" for p in lookup_problems(root, e, ann, grammar.moves))
    return failures, legacy


def lookup_problems(root: Path, entry: dict, ann: dict | None, moved: dict[str, str]) -> list[str]:
    """The entry's audit record carries the lookup over every file the entry names, each rule answered
    (H-18, decision 1). `audit:` is read whether or not the grammar requires it; `audit:waived` is not checked."""
    from . import lookup
    from .release_artifacts import token
    audit = token(entry, "audit")
    if audit == "waived":
        return []
    if not audit:
        return ["cites no audit: record, and the do-not-repeat lookup is written into one by `rig lookup --write`: "
                "add audit:<path> to the annotation, or audit:waived"]
    path = root / audit
    if not path.is_file():
        return [f"audit:{audit} does not exist"]
    files = [f.replace("\\", "/") for f in (ann or {}).get("files", [])]
    return [f"audit:{audit}: {p}" for p in lookup.problems(path.read_text(encoding="utf-8"), files, moved)]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--report"]):
        print("usage: python -m intellirig.causal_lint [--report]")
        return 2
    try:
        root, cfg = rig_config.load()
        failures, legacy = lint(root, cfg)
    except (rig_config.ConfigError, rig_rules.RuleError, ValueError) as e:
        print(f"intellirig.causal_lint: {e}")
        return 1
    if argv == ["--report"]:
        for line in legacy:
            print(f"legacy: {line}")
    for line in failures:
        print(f"FAIL: {line}")
    if not cfg["grammar"]["adopted"]:
        print("intellirig.causal_lint: grammar.adopted is not set, so nothing is required yet")
    print(f"intellirig.causal_lint: {len(failures)} failing, {len(legacy)} legacy")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
