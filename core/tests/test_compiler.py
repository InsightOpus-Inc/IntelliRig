# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import copy
import json
from pathlib import Path

import pytest

from intellirig import compiler, config, rules

ROOT = Path(__file__).resolve().parents[2]


def comp(**over):
    cfg = copy.deepcopy(config.DEFAULTS)
    cfg["compiler"].update({"promotion_adopted": "2026-06-01", **over})
    return compiler.Compiler(cfg)


def rule(kind="prose", occ=("2026-01-01", "2026-02-01"), **enf):
    return {"occurrences": list(occ), "enforcement": {"kind": kind, "ref": "r", **enf}}


@pytest.mark.parametrize("meta,state", [
    (rule(occ=("2026-01-01",)), "ok"),
    (rule(), "due"),
    (rule(kind="gate"), "promoted"),
    (rule(kind="test"), "promoted"),
    (rule(decided="owner, 2026-10-06"), "decided"),
    (rule(decided="me, whenever"), "due"),
    (rule(planned="D-H-18-1"), "planned"),
    ({"occurrences": ["2026-01-01", "2026-02-01"]}, "due"),
])
def test_promotion_state(meta, state):
    assert comp().promotion_state(meta) == state


def test_planned_reads_due_once_its_deferral_resolves():
    meta = rule(planned="D-H-18-1")
    assert comp().promotion_state(meta, open_ious={"D-H-18-1"}) == "planned"
    assert comp().promotion_state(meta, open_ious=set()) == "due"


def test_the_decider_is_the_configured_owner_role():
    cfg = copy.deepcopy(config.DEFAULTS)
    cfg["owner_role"] = "maintainer"
    c = compiler.Compiler(cfg)
    assert c.promotion_state(rule(decided="maintainer, 2026-10-06")) == "decided"
    assert c.promotion_state(rule(decided="owner, 2026-10-06")) == "due"


def test_threshold_is_configurable():
    assert comp(strike_threshold=3).promotion_state(rule()) == "ok"


def test_only_a_new_strike_fails_the_gate():
    assert comp().is_new_strike(rule(occ=("2026-01-01", "2026-06-01")))
    assert not comp().is_new_strike(rule(occ=("2026-01-01", "2026-05-31")))
    assert not comp(promotion_adopted=None).is_new_strike(rule(occ=("2026-01-01", "2030-01-01")))


def test_triage_rows_are_checked():
    files = {"a": rule()}
    rows = [{"id": "a", "proposal": "promote", "reason": "r", "ruling": "promote"},
            {"id": "a", "proposal": "decide", "reason": "r", "ruling": None},
            {"id": "ghost", "proposal": "x", "reason": ""}]
    problems = " | ".join(comp().triage_problems({"rows": rows}, files))
    for expected in ("names its mechanism", "ruling without a reason", "carries its date",
                     "a has two rows", "ghost is not a rule", "proposal must be", "needs a reason"):
        assert expected in problems


def test_a_ruling_on_file_does_not_build_its_check():
    c = comp()
    triage = {"rows": [{"id": "a", "ruling": "promote", "ruled_at": "2026-10-15"},
                       {"id": "b", "ruling": "decide", "ruled_at": "2026-10-15"}]}
    unapplied = c.ruling_problems(triage, {"a": rule(), "b": rule()})
    assert len(unapplied) == 2 and "ruled promote on 2026-10-15" in unapplied[0]
    applied = {"a": rule(kind="hook"), "b": rule(decided="owner, 2026-10-16")}
    assert c.ruling_problems(triage, applied) == []
    assert c.ruling_problems(triage, {"a": rule(planned="D-9-1"), "b": rule(kind="gate")}) == []


def test_untriaged_drops_ruled_rules():
    due = [("a", {}), ("b", {})]
    assert comp().untriaged(due, {"rows": [{"id": "a", "ruling": "decide"}, {"id": "b", "ruling": None}]}) == ["b"]


# ------------------------------------------------------------------ the gate

RULE = """---
name: {name}
description: "d"
transfer: practice
origin: induced
enforcement: {{kind: {kind}, ref: "why"}}
occurrences: [{occ}]
---
body
"""


def write_rule(repo, name, kind="prose", occ='"2026-01-01"'):
    (repo / "rig" / "rules" / f"{name}.md").write_text(RULE.format(name=name, kind=kind, occ=occ))


def test_gate_passes_below_threshold(repo):
    repo.configure(compiler={"promotion_adopted": "2026-06-01"})
    write_rule(repo, "one")
    assert compiler.check(*config.load(repo)) == ([], [])


def test_gate_reports_backlog_and_fails_a_new_strike(repo):
    repo.configure(compiler={"promotion_adopted": "2026-06-01"})
    write_rule(repo, "old", occ='"2026-01-01", "2026-02-01"')
    write_rule(repo, "fresh", occ='"2026-01-01", "2026-07-01"')
    write_rule(repo, "built", kind="gate", occ='"2026-01-01", "2026-07-01"')
    failures, notes = compiler.check(*config.load(repo))
    assert len(failures) == 1 and failures[0].startswith("fresh:")
    assert len(notes) == 1 and notes[0].startswith("old:")


def test_gate_fails_a_malformed_rule(repo):
    (repo / "rig" / "rules" / "bad.md").write_text("---\nname: bad\n---\nbody\n")
    failures, _ = compiler.check(*config.load(repo))
    assert any("transfer must be" in f for f in failures)


def test_a_corrupt_triage_file_is_an_error_not_empty(repo):
    write_rule(repo, "one")
    triage = repo / "rig" / "records" / "promotion-triage.json"
    triage.parent.mkdir(parents=True)
    triage.write_text("{broken")
    with pytest.raises(json.JSONDecodeError):
        compiler.check(*config.load(repo))


# ------------------------------------------------------- the shipped rules


def test_every_shipped_rule_is_well_formed_and_adoptable():
    files = {slug: m for slug, m in rules.load_all(ROOT / "rules").items()
             if not (ROOT / "rules" / "local" / f"{slug}.md").exists()}       # local rules are this repository's own
    assert files, "the repo ships rules"
    problems = [p for slug, m in files.items() for p in rules.check(slug, m)]
    assert problems == []
    for slug, m in files.items():
        assert m["origin"] == "adopted", f"{slug}: a rule shipped to other projects is adopted"
        assert m["transfer"] in ("practice", "craft"), slug
        assert not m.get("occurrences"), f"{slug}: strikes belong to the project that took them"


def test_metadata_may_be_nested():
    meta, body = rules.parse("---\nname: n\nmetadata:\n  transfer: craft\n---\n\nbody\n")
    assert meta == {"name": "n", "transfer": "craft"} and body == "body\n"


def test_unparseable_frontmatter_is_an_error():
    with pytest.raises(rules.RuleError):
        rules.parse("---\na: [unclosed\n---\nbody")
    with pytest.raises(rules.RuleError):
        rules.parse("no frontmatter")
