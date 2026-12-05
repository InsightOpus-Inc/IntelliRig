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
        return sorted(str(x)[:10] for x in (meta.get("occurrences") or []))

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


def check(root: Path, cfg: dict) -> tuple[list[str], list[str]]:
    """(failures, notes) for the commit gate."""
    comp = Compiler(cfg)
    folders = rig_config.rule_folders(root, cfg)
    lint = rig_rules.lint(folders)                  # overlays name an imported seed; seeds hold no project's strikes
    if lint:
        return lint, []
    files = rig_rules.load_all(folders)
    triage = load_triage(root / cfg["paths"]["promotion_triage"])
    failures = [p for slug, meta in sorted(files.items()) for p in rig_rules.check(slug, meta)]
    failures += comp.triage_problems(triage, files)
    failures += comp.ruling_problems(triage, files)
    notes = []
    for slug, meta in comp.due_rules(files):
        n = len(comp.strikes(meta))
        line = (f"{slug}: {n} strikes and still prose with no decision: promote it to a check, "
                f"plan the check on a deferral, or record the {comp.owner}'s decision to keep it prose")
        (failures if comp.is_new_strike(meta) else notes).append(line)
    return failures, notes


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["--check"], []):
        print("usage: python -m intellirig.compiler --check")
        return 2
    try:
        root, cfg = rig_config.load()
        failures, notes = check(root, cfg)
    except (rig_config.ConfigError, rig_rules.RuleError, json.JSONDecodeError) as e:
        print(f"intellirig.compiler: {e}")
        return 1
    for n in notes:
        print(f"backlog: {n}")
    for f in failures:
        print(f"FAIL: {f}")
    print(f"intellirig.compiler: {len(failures)} failing, {len(notes)} in backlog")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
