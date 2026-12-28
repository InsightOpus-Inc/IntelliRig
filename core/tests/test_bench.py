# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The bench: rulings attributed from git and the approval record, depth per class, reversals by cause."""
import json
import subprocess

import pytest

from intellirig import bench, config as rig_config
from intellirig.causal_grammar import Grammar

HEAD = "# Change log\n\n"
PLAN = """---
approved:
  by: "{who}"
  at: "2026-03-0{n}T10:00:00Z"
  message: "go ahead"
---
# Plan {n}
"""


def git(root, *args, who="Asha <asha@example.com>"):
    name, mail = who.rsplit(" <", 1)
    r = subprocess.run(["git", "-C", str(root), "-c", f"user.name={name}", "-c", f"user.email={mail[:-1]}", *args],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "docs/history").mkdir(parents=True)
    (tmp_path / "docs/records/plans").mkdir(parents=True)
    (tmp_path / "rig/rules").mkdir(parents=True)
    (tmp_path / "rig.config.json").write_text(json.dumps({"bench": {"qualifying_rulings": 2}}))
    (tmp_path / "docs/history/change-log.md").write_text(HEAD)
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "start")
    return tmp_path


def entry(root, who, date, title, body):
    """Each person commits their own entry, newest first, as in real use."""
    log = root / "docs/history/change-log.md"
    log.write_text(log.read_text().replace(HEAD, f"{HEAD}- **{date}** {title}\n  **Trigger:** {body}\n\n", 1))
    git(root, "add", "-A", who=who)
    git(root, "commit", "-qm", title, who=who)


def rep(root):
    return bench.report(root, rig_config.load(root)[1])


ASHA, BEN = "Asha <asha@example.com>", "Ben <ben@example.com>"


def test_a_ruling_belongs_to_whoever_committed_it_and_depth_counts_people_who_qualify(repo):
    entry(repo, ASHA, "2026-01-01", "one", "[cause:planned] x **Deferred:** [D-a-1 blocked_by:owner cat:ops] a")
    entry(repo, ASHA, "2026-01-02", "two", "[cause:planned] x **Deferred:** [D-a-2 blocked_by:owner cat:ops] b")
    entry(repo, BEN, "2026-01-03", "three", "[cause:planned resolves:D-a-1] done **Deferred:** [D-b-1 blocked_by:owner cat:ops] c")
    r = rep(repo)
    ops = next(c for c in r["classes"] if c["class"] == "ops")
    assert ops["depth"] == 2 and ops["state"] == bench.DEEP and ops["rulings"] == 4
    assert [(b["name"], b["rulings"]) for b in ops["bench"]] == [("Asha", 2), ("Ben", 2)]     # Ben: one settled, one deferred
    assert [(p["name"], p["rulings"], p["on_bench_for"]) for p in r["people"]] == [("Asha", 2, ["ops"]), ("Ben", 2, ["ops"])]
    assert r["unattributed"] == 0 and "ops" not in r["shallow"]


def test_one_person_is_a_concentration_and_owed_work_with_nobody_is_critical(repo):
    entry(repo, ASHA, "2026-01-01", "one", "[cause:planned] x **Deferred:** [D-a-1 blocked_by:owner cat:ops] a")
    entry(repo, ASHA, "2026-01-02", "two", "[cause:planned] x **Deferred:** [D-a-2 blocked_by:owner cat:ops] b")
    entry(repo, BEN, "2026-01-03", "three", "[cause:planned] x **Deferred:** [D-s-1 blocked_by:owner cat:sensitive] c")
    r = rep(repo)
    state = {c["class"]: c for c in r["classes"]}
    assert state["ops"]["state"] == bench.CONCENTRATION and state["ops"]["depth"] == 1
    assert state["sensitive"]["state"] == bench.CRITICAL and state["sensitive"]["building"][0]["name"] == "Ben"
    assert state["close"]["state"] == bench.NONE
    cfg = rig_config.load(repo)[1]
    assert bench.problems(repo, cfg) == ["sensitive: 1 open deferral(s) and nobody with 2 rulings in that class"]
    text = bench.render(r, "ops")
    assert "ops           1      concentration" in text and "D-a-2  asha@example.com" in text


def test_a_reversal_counts_only_when_the_judgment_was_wrong(repo):
    entry(repo, ASHA, "2026-01-01", "one", "[cause:planned] x **Deferred:** [D-a-1 blocked_by:owner cat:ops] a")
    entry(repo, ASHA, "2026-01-02", "two", "[cause:planned] x **Deferred:** [D-a-2 blocked_by:owner cat:ops] b")
    entry(repo, BEN, "2026-02-01", "wrong call", "[cause:audit overturns:D-a-1 because:judgment] it should not have waited")
    entry(repo, BEN, "2026-02-02", "moved on", "[cause:vendor overturns:D-a-2 because:world] the vendor changed")
    asha = next(p for p in rep(repo)["people"] if p["name"] == "Asha")
    assert asha["rulings"] == 2 and asha["reversed_on_judgment"] == 1 and asha["overturned_by_the_world"] == 1
    assert asha["reversal_rate"] == 0.5
    assert "(1 overturned by the world, not counted)" in bench.render(rep(repo))


def test_plan_approvals_and_rule_rulings_are_rulings_too(repo):
    for n, who in ((1, ASHA), (2, ASHA), (3, BEN)):
        (repo / f"docs/records/plans/p{n}.md").write_text(PLAN.format(who=who, n=n))
    (repo / "rig/rules/stays-prose.md").write_text(
        "---\ndescription: d\ntransfer: craft\norigin: induced\nenforcement:\n  kind: prose\n  ref: \"prose: judgment\"\n"
        "  decided: \"owner, 2026-03-05\"\noccurrences: [2026-01-01, 2026-01-02]\n---\nbody\n")
    git(repo, "add", "-A", who=BEN)
    git(repo, "commit", "-qm", "plans and a ruling", who=BEN)
    r = rep(repo)
    decision = next(c for c in r["classes"] if c["class"] == "decision")
    assert decision["rulings"] == 3 and [b["name"] for b in decision["bench"]] == ["Asha"]   # approved.by, not the committer
    ruled = [x for x in r["rulings"] if x["kind"] == "ruled"]
    assert ruled == [{"kind": "ruled", "cls": "harness", "ref": "rule:stays-prose", "date": "2026-03-05", "who": "ben@example.com"}]


def test_h39_a3_an_entry_that_cites_one_plan_overturns_another_plans_approval(repo):
    """H-39 A3, decision 3: the entry closes plan 2 and overturns plan 1. The overturning lands on plan 1's
    approval and on nothing of plan 2, and the lint passes the entry."""
    from intellirig import causal_lint
    for n, who in ((1, ASHA), (2, ASHA)):
        (repo / f"docs/records/plans/p{n}.md").write_text(PLAN.format(who=who, n=n))
    git(repo, "add", "-A", who=ASHA)
    git(repo, "commit", "-qm", "two plans", who=ASHA)
    entry(repo, BEN, "2026-04-01", "plan 2 shipped, and plan 1 was wrong",
          "[cause:audit plan:docs/records/plans/p2.md overturns:docs/records/plans/p1.md because:judgment] "
          "the first plan's decision was wrong on the evidence it had")
    cfg = rig_config.load(repo)[1]
    assert not [f for f in causal_lint.lint(repo, cfg)[0] if "without citing it" in f]
    r = rep(repo)
    approved = {x["ref"]: x for x in r["rulings"] if x["kind"] == "approved"}
    (over,) = approved["docs/records/plans/p1.md"]["overturned"]
    assert over["because"] == "judgment" and over["date"] == "2026-04-01"
    assert "overturned" not in approved["docs/records/plans/p2.md"]
    asha = next(p for p in r["people"] if p["name"] == "Asha")
    assert asha["rulings"] == 2 and asha["reversed_on_judgment"] == 1 and asha["reversal_rate"] == 0.5


def test_two_addresses_of_one_person_are_one_person(repo):
    cfg_path = repo / "rig.config.json"
    cfg_path.write_text(json.dumps({"bench": {"qualifying_rulings": 2, "aliases": {"asha@old.example": "asha@example.com"}}}))
    entry(repo, ASHA, "2026-01-01", "one", "[cause:planned] x **Deferred:** [D-a-1 blocked_by:owner cat:ops] a")
    entry(repo, "Asha <asha@old.example>", "2026-01-02", "two", "[cause:planned] x **Deferred:** [D-a-2 blocked_by:owner cat:ops] b")
    r = rep(repo)
    assert [p["who"] for p in r["people"]] == ["asha@example.com"] and r["people"][0]["rulings"] == 2


def test_an_entry_not_yet_committed_belongs_to_this_clones_identity(repo):
    git(repo, "config", "user.name", "Cy")
    git(repo, "config", "user.email", "cy@example.com")
    log = repo / "docs/history/change-log.md"
    log.write_text(log.read_text() + "- **2026-01-01** one\n  **Trigger:** [cause:planned] **Deferred:** [D-a-1 blocked_by:owner cat:ops] a\n")
    assert rep(repo)["rulings"][0]["who"] == "cy@example.com"


@pytest.mark.parametrize("annotation, problem", [
    ("[cause:audit overturns:D-a-1 because:judgment]", None),
    ("[cause:audit overturns:rule:a-rule because:world]", None),
    ("[cause:audit overturns:D-nope-9 because:judgment]", "overturns:D-nope-9 names no deferral"),
    ("[cause:audit overturns:D-a-1]", "overturns: needs because:judgment"),
    ("[cause:audit overturns:D-a-1 because:spite]", "overturns: needs because:judgment"),
    ("[cause:audit because:world]", "it needs overturns:<what>"),
])
def test_the_lint_holds_an_overturning_to_something_on_the_record_and_a_reason(annotation, problem):
    g = Grammar({**rig_config.DEFAULTS["grammar"], "adopted": "2026-01-01"})
    found = g.check_entry("2026-02-01", f"- **2026-02-01** t\n  **Trigger:** {annotation} why", {"D-a-1"}, {"a-rule"})
    assert (found == []) if problem is None else any(problem in f for f in found), found
