# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The judgment compiler's promotion check: a rule that keeps recurring is
promoted to a check, or explicitly decided to stay prose.

Compiling a rule writes it down. Nothing then asks whether a rule that keeps
striking is still only prose, and prose does not stop recurrence: a model reads
it and chooses to follow it. This module is that question, asked at every
commit.

  promotion_state(meta, open_ious) ->
     promoted   enforcement.kind is one of the promoted kinds (gate, hook, oracle, test)
     decided    prose, with `decided: "<owner_role>, YYYY-MM-DD"` (ref holds the reason)
     planned    prose, with `planned: D-...`, while that deferral is open
     due        prose (or no enforcement) at the strike threshold, none of the above
     ok         below the strike threshold

A ruling on file does not build its check. So a triage file of proposals and
rulings is compared with the rules it names: `ruling_problems` lists every
ruled row whose rule file does not show the ruling.

Run as a gate:  python -m intellirig.compiler --check
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from . import config as rig_config
from . import rules as rig_rules

RIG = {
    "scope": "harness", "block": "compiler", "role": "gate", "fires": ["commit-l1"],
    "reads": ["rules", "promotion-triage"],
    "summary": "is a recurring rule promoted, decided, planned or due; rulings match the rules they name",
}

PLANNED_RX = re.compile(r"^D-[A-Za-z0-9.-]+-\d+$")
RULED_AT_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PROPOSALS = ("promote", "decide")
RULINGS = ("promote", "decide", None)


class Compiler:
    def __init__(self, cfg: dict):
        c = cfg["compiler"]
        self.threshold: int = c["strike_threshold"]
        self.adopted: str | None = c.get("promotion_adopted")
        self.promoted_kinds = tuple(c["promoted_kinds"])
        self.owner = cfg["owner_role"]
        self._decided = re.compile(rf"^{re.escape(self.owner)}, \d{{4}}-\d{{2}}-\d{{2}}$")

    @staticmethod
    def strikes(meta: dict) -> list[str]:
        return sorted(rig_rules.dates(meta.get("occurrences")))

    def enforcement_state(self, meta: dict, open_ious: set[str] | None = None) -> str:
        """What the rule file records, whatever its strike count. A ruling is
        checked against this directly, because a ruling binds the rule it names
        however many strikes it has."""
        enf = meta.get("enforcement") if isinstance(meta.get("enforcement"), dict) else {}
        kind = enf.get("kind")
        if kind in self.promoted_kinds:
            return "promoted"
        if kind == "prose" and self._decided.match(str(enf.get("decided") or "")):
            return "decided"
        planned = str(enf.get("planned") or "")
        if kind == "prose" and PLANNED_RX.match(planned) and (open_ious is None or planned in open_ious):
            return "planned"
        return "due"

    def promotion_state(self, meta: dict, open_ious: set[str] | None = None) -> str:
        if len(self.strikes(meta)) < self.threshold:
            return "ok"
        return self.enforcement_state(meta, open_ious)

    def due_rules(self, files: dict, open_ious: set[str] | None = None) -> list[tuple[str, dict]]:
        return [(slug, m) for slug, m in sorted(files.items())
                if self.promotion_state(m, open_ious) == "due"]

    def is_new_strike(self, meta: dict) -> bool:
        """The newest strike falls on or after adoption. Earlier strikes are the
        backlog a project brings with it: reported, triaged once, never failed."""
        s = self.strikes(meta)
        return bool(s) and bool(self.adopted) and s[-1] >= self.adopted

    # ------------------------------------------------------------------ triage

    def triage_problems(self, triage: dict, files: dict) -> list[str]:
        out, seen = [], set()
        for r in triage.get("rows", []):
            rid = r.get("id")
            if rid in seen:
                out.append(f"promotion triage: {rid} has two rows")
            seen.add(rid)
            if rid not in files:
                out.append(f"promotion triage: {rid} is not a rule")
            if r.get("proposal") not in PROPOSALS:
                out.append(f"promotion triage: {rid}: proposal must be one of {PROPOSALS}")
            if not str(r.get("reason") or "").strip():
                out.append(f"promotion triage: {rid}: a proposal needs a reason")
            if r.get("proposal") == "promote" and not str(r.get("mechanism") or "").strip():
                out.append(f"promotion triage: {rid}: a promote proposal names its mechanism")
            ruling = r.get("ruling")
            if ruling not in RULINGS:
                out.append(f"promotion triage: {rid}: ruling must be promote, decide or null")
            if ruling is not None and not str(r.get("ruling_reason") or "").strip():
                out.append(f"promotion triage: {rid}: a ruling without a reason is "
                           "indistinguishable from a waiver")
            if ruling is not None and not RULED_AT_RX.match(str(r.get("ruled_at") or "")):
                out.append(f"promotion triage: {rid}: a ruling carries its date (ruled_at: YYYY-MM-DD)")
        return out

    def ruling_problems(self, triage: dict, files: dict, open_ious: set[str] | None = None) -> list[str]:
        """Every ruled row whose rule file does not show the ruling."""
        applied = {"promote": ("promoted", "planned"), "decide": ("decided", "promoted")}
        how = {
            "promote": f"build the check (enforcement kind {' | '.join(self.promoted_kinds)}) "
                       "or plan it on an open deferral (planned: D-...)",
            "decide": f"record it in the rule (decided: \"{self.owner}, YYYY-MM-DD\", the reason "
                      "in ref), or re-rule the row if later evidence overtook the decision",
        }
        out = []
        for r in triage.get("rows", []):
            rid, ruling = r.get("id"), r.get("ruling")
            if ruling not in applied or rid not in files:
                continue                      # an unknown rule is triage_problems' to name
            state = self.enforcement_state(files[rid], open_ious)
            if state not in applied[ruling]:
                out.append(f"promotion ruling not applied: {rid} was ruled {ruling} on "
                           f"{r.get('ruled_at') or 'an unrecorded date'} and its rule file "
                           f"reads {state}: {how[ruling]}")
        return out

    @staticmethod
    def untriaged(due: list[tuple[str, dict]], triage: dict) -> list[str]:
        ruled = {r["id"] for r in triage.get("rows", []) if r.get("ruling")}
        return [slug for slug, _ in due if slug not in ruled]


def load_triage(path: Path) -> dict:
    """A missing file is an empty triage. An unreadable one is an error: a
    reader that treats a corrupt file as empty hides every ruling in it."""
    if not path.exists():
        return {"rows": []}
    return json.loads(path.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ enforcement that exists (H-18, decision 2)

HOW_TO_APPLY = re.compile(r"^\s*(?:\*\*How to apply\b|#{1,6}\s+How to apply\b)", re.M | re.I)


def deferrals(root: Path, cfg: dict) -> dict[str, bool]:
    """{deferral id: open} over the change logs and the commits, as the causal graph reads them."""
    from . import causal_graph
    full = causal_graph.with_commits(causal_graph.build(root, cfg), root, cfg)
    return {k: bool(n.get("open")) for k, n in full["nodes"].items() if n["type"] == "deferral"}


def _defined(path: Path, names: list[str]) -> bool:
    """`path` defines each of `names` as a function or class (read, never imported)."""
    import ast
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError, ValueError):
        return False
    defined = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    return all(n in defined for n in names)


def _gates(root: Path, cfg: dict) -> set[str]:
    """What a gate ref may name: a manifest line that runs, and each level-2 and harness-level run, by label or
    by command."""
    from .registry import fast_gates
    out = {g["command"] for g in fast_gates(root, cfg) if "off" not in g}
    for run in [*cfg["release"].get("level2", []), *cfg["release"].get("harness_runs", [])]:
        out |= {str(run.get("label") or ""), str(run.get("cmd") or "")}
    return out - {""}


def _oracles(cfg: dict) -> set[str]:
    from .oracles import ORACLES
    return {fn.__name__ for fn in ORACLES} | {f"command:{c['name']}" for c in cfg["oracles"]["commands"]
                                              if isinstance(c, dict) and c.get("name")}


class Resolver:
    """Asks whether each rule's enforcement names something that exists. Reads what it needs once."""

    def __init__(self, root: Path, cfg: dict, comp: Compiler, known: dict[str, bool]):
        self.root, self.cfg, self.comp, self.known = root, cfg, comp, known
        self._guard: dict | None = None
        self._gate: set[str] | None = None

    def guard(self) -> dict:
        if self._guard is None:
            from . import guard
            try:
                self._guard = guard.entries(self.root)
            except Exception:                                  # the guard lint names an unreadable registry
                self._guard = {}
        return self._guard

    def gates(self) -> set[str]:
        if self._gate is None:
            self._gate = _gates(self.root, self.cfg)
        return self._gate

    def problems(self, slug: str, meta: dict, body: str) -> list[str]:
        out = []
        if not HOW_TO_APPLY.search(body or ""):
            out.append(f"{slug}: the rule's text has no \"How to apply\" section: say how a reader applies it")
        enf = meta.get("enforcement") if isinstance(meta.get("enforcement"), dict) else {}
        kind, ref = enf.get("kind"), str(enf.get("ref") or "").strip()
        if kind == "test":
            path, _, rest = ref.partition("::")
            names = [n for n in rest.split("::") if n]
            if not names:
                out.append(f"{slug}: enforcement.ref of a test is <path>::<name>, got `{ref}`")
            elif not (self.root / path).is_file():
                out.append(f"{slug}: enforcement.ref names the test file {path}, which does not exist")
            elif not _defined(self.root / path, names):
                out.append(f"{slug}: enforcement.ref names {'::'.join(names)} in {path}, which defines no such "
                           "function or class")
        elif kind == "hook":
            gid = ref.removeprefix("guard:")
            if gid not in self.guard():
                out.append(f"{slug}: enforcement.ref names guard entry `{gid}`, which is not in force here")
        elif kind == "gate":
            not_run = self.gate_not_run(slug, meta)
            if not_run:
                out.append(not_run)
        elif kind == "oracle":
            if ref not in _oracles(self.cfg):
                out.append(f"{slug}: enforcement.ref names the oracle `{ref}`, which is no built-in oracle and no "
                           "command:<name> of the project's")
        elif kind == "prose" and len(self.comp.strikes(meta)) >= self.comp.threshold:
            planned = str(enf.get("planned") or "").strip()
            decided = self.comp._decided.match(str(enf.get("decided") or ""))
            if planned and not decided and not self.known.get(planned):
                state = "resolved" if planned in self.known else "declared nowhere"
                out.append(f"{slug}: enforcement.planned names {planned}, which is {state}: build the check, plan "
                           f"it on an open deferral, or record the {self.comp.owner}'s decision to keep it prose")
        return out

    def gate_not_run(self, slug: str, meta: dict) -> str | None:
        """What is said of a rule whose enforcement names a gate this project does not run, or None."""
        enf = meta.get("enforcement") if isinstance(meta.get("enforcement"), dict) else {}
        ref = str(enf.get("ref") or "").strip()
        if enf.get("kind") != "gate" or ref in self.gates():
            return None
        return (f"{slug}: enforcement.ref names the gate `{ref}`, which is no gates-manifest line that "
                "runs and no level-2 or harness-level run")


# What ends a `seed:` line (H-40, decision 9): where a project switches the check on.
SEED_CHECK_ON = ("To run it here, name it as a run in `release.level2` of rig.config.json; until then nothing is "
                 "owed for it")


def check(root: Path, cfg: dict) -> tuple[list[str], list[str]]:
    """(failures, notes) for the commit gate. The notes hold a seed's check this project does not run too, as they
    did before `main` printed those apart: `judged` says which they are."""
    failures, notes = judged(root, cfg)
    return failures, [line for line, _ in notes]


def judged(root: Path, cfg: dict) -> tuple[list[str], list[tuple[str, bool]]]:
    """(failures, notes), each note marked: is it a seed's check that this project does not run.

    A seed rule whose enforcement names a gate the project does not run is marked, and `main` prints and counts
    it apart from the backlog (H-40, decision 9): a check IntelliRig ships switched off is not a debt the project
    brought with it, and up to 0.25.6 a project fresh from `rig init` read `1 in backlog` for it. A seed rule's
    other findings, and whatever a rule of the project's own names, are where they were."""
    comp = Compiler(cfg)
    folders = rig_config.rule_folders(root, cfg)
    lint = rig_rules.lint(folders)                  # overlays name an imported seed; seeds hold no project's strikes
    if lint:
        return lint, []
    rules_in_force = rig_rules.load(folders)
    files = {slug: r["meta"] for slug, r in rules_in_force.items()}
    triage = load_triage(root / cfg["paths"]["promotion_triage"])
    resolve = bool(cfg["compiler"].get("resolve_refs"))
    known = deferrals(root, cfg) if resolve else {}
    open_ious = {k for k, is_open in known.items() if is_open} if resolve else None
    declared = set(cfg.get("roles") or {})
    failures = [p for slug, meta in sorted(files.items()) for p in rig_rules.check(slug, meta, declared)]
    failures += comp.triage_problems(triage, files)
    failures += comp.ruling_problems(triage, files, open_ious)
    notes: list[tuple[str, bool]] = []
    if resolve:
        resolver = Resolver(root, cfg, comp, known)
        for slug, r in sorted(rules_in_force.items()):
            found = resolver.problems(slug, r["meta"], r["body"])
            # A seed rule is the seed source's to change: the project hears of it and is not stopped by it.
            if r["source"] == "seed":
                not_run = resolver.gate_not_run(slug, r["meta"])
                notes.extend((line, line == not_run) for line in found)
            else:
                failures.extend(found)
    for slug, meta in comp.due_rules(files, open_ious):
        n = len(comp.strikes(meta))
        line = (f"{slug}: {n} strikes and still prose with no decision: promote it to a check, "
                f"plan the check on a deferral, or record the {comp.owner}'s decision to keep it prose")
        if comp.is_new_strike(meta):
            failures.append(line)
        else:
            notes.append((line, False))
    return failures, notes


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["--check"], []):
        print("usage: python -m intellirig.compiler --check")
        return 2
    try:
        root, cfg = rig_config.load()
        failures, notes = judged(root, cfg)
    except (rig_config.ConfigError, rig_rules.RuleError, json.JSONDecodeError) as e:
        print(f"intellirig.compiler: {e}")
        return 1
    backlog = [line for line, seed_check in notes if not seed_check]
    seed = [line for line, seed_check in notes if seed_check]
    for n in backlog:
        print(f"backlog: {n}")
    for s in seed:
        print(f"seed: {s}. {SEED_CHECK_ON}")
    for f in failures:
        print(f"FAIL: {f}")
    print(f"intellirig.compiler: {len(failures)} failing, {len(backlog)} in backlog, {len(seed)} seed check(s) not "
          "run here")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
