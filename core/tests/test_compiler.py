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


def test_h40_a6_every_reader_of_a_rules_strikes_gives_the_same_days_and_leaves_out_what_is_no_date(repo):
    """H-40 A6. A YAML date, a quoted date and a timestamp are one day each to every reader, and a mapping is in no
    reader's output. Up to 0.25.6 each reader took the first ten characters of whatever an item was, so a mapping
    was a strike that printed as `{'date': '`. The rule is read from its file: the YAML decides each item's type."""
    from intellirig import causal_graph, receipts, seeds
    days = ["2026-01-01", "2026-02-01", "2026-03-01"]
    write_rule(repo, "mixed", occ='2026-01-01, "2026-02-01", 2026-03-01T10:30:00Z, {date: "2026-04-01", note: "a mapping"}')
    cfg = config.load(repo, check_requires=False)[1]
    meta = rules.load_all(config.rule_folders(repo, cfg))["mixed"]
    assert len(meta["occurrences"]) == 4 and isinstance(meta["occurrences"][3], dict)     # as the file holds them
    assert rules.dates(meta["occurrences"]) == days
    assert compiler.Compiler(cfg).strikes(meta) == days
    assert causal_graph.build(repo, cfg)["nodes"]["rule:mixed"]["strikes"] == days
    repo.git("add", "-A")
    repo.git("commit", "-qm", "a rule")
    assert receipts.rules_at(repo, cfg, "HEAD", "2026-02-15")["strikes_by_origin"] == {"induced": 2}
    assert receipts.rules_at(repo, cfg, "HEAD", "2026-12-31")["strikes_by_origin"] == {"induced": 3}    # at 0.25.6: 4
    assert "{" not in json.dumps(causal_graph.build(repo, cfg)["nodes"]["rule:mixed"]["strikes"])
    failures, _ = compiler.check(repo, cfg)                                  # and the gate refuses the rule
    assert [f for f in failures if f.startswith("mixed: occurrences holds {'date': '2026-04-01'")], failures

    # A seed rule's strikes, as `rig seeds show` prints them from its overlay.
    repo.configure(seeds=[{"source": "lab", "dev": "lab-seeds"}])
    (repo / "lab-seeds" / "rules" / "practice").mkdir(parents=True)
    (repo / "lab-seeds" / "seed.json").write_text(json.dumps({"version": "1.0"}))
    (repo / "lab-seeds" / "rules" / "practice" / "seeded.md").write_text(
        RULE.format(name="seeded", kind="prose", occ="").replace("origin: induced", 'origin: adopted\nevidence: "e"'))
    (repo / "rig" / "rules" / "seeded.md").write_text(
        '---\nextends: lab/seeded@1.0\noccurrences: [2026-01-01, "2026-02-01", 2026-03-01T10:30:00Z, {date: "2026-04-01"}]\n---\n')
    cfg = config.load(repo, check_requires=False)[1]
    assert f"strikes: {', '.join(days)}\n" in seeds.show(repo, cfg, "seeded") + "\n"


def test_h40_a11_the_graphs_rule_node_gives_refused_strikes_as_days_and_leaves_out_what_is_no_date(repo):
    """H-40 A11 (Amendment 1): the eleventh reader. The causal graph's rule node took the first ten characters of
    each item of `refused`, so a mapping there was a refused strike, which the scorecard reads from the node. A
    rule whose items are dates gives the node it gave at 0.25.6."""
    from intellirig import causal_graph
    days = ["2026-01-01", "2026-02-01", "2026-03-01"]
    dated = '2026-01-01, "2026-02-01", 2026-03-01T10:30:00Z'
    mapping = '{date: "2026-04-01", note: "a mapping"}'

    def with_refused(name, occ, refused):
        text = RULE.format(name=name, kind="gate", occ=occ).replace("occurrences:", f"refused: [{refused}]\noccurrences:")
        (repo / "rig" / "rules" / f"{name}.md").write_text(text)

    with_refused("mixed", f"{dated}, {mapping}", f"{dated}, {mapping}")
    with_refused("dated", dated, dated)
    with_refused("no-date", f"{dated}, {mapping}", mapping)
    write_rule(repo, "none", occ=dated)
    cfg = config.load(repo, check_requires=False)[1]
    files = rules.load_all(config.rule_folders(repo, cfg))
    assert isinstance(files["mixed"]["refused"][3], dict)                    # as the file holds them
    nodes = causal_graph.build(repo, cfg)["nodes"]
    assert nodes["rule:mixed"]["refused"] == days and nodes["rule:mixed"]["strikes"] == days
    assert "{" not in json.dumps(nodes["rule:mixed"]["refused"])
    # A rule of dates: the node is what the old reading of each item gave.
    assert nodes["rule:dated"]["refused"] == sorted(str(d)[:10] for d in files["dated"]["refused"]) == days
    # The key is there only for a rule that has a refused strike: not for one with no list, nor for one whose
    # only item is no date.
    assert "refused" not in nodes["rule:none"] and "refused" not in nodes["rule:no-date"]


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
    files = rules.load_all(ROOT / "seeds" / "rules")                         # the shipped rules are seeds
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
