# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Self-evaluation: the scorecard, the oracles and the receipts, over a real
repository with real commits. Rows are read at each entry's commit."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from intellirig import causal_graph as cg, config, librarian, oracles, receipts, scorecard

RULE = """---
description: a guard that matches prose fires on a comment
transfer: craft
origin: ruled
enforcement: {{kind: prose, ref: judgment}}
occurrences: [{occ}]
---
{body}
"""
HEAD = "# Change log\n\n"
E1 = ("- **2026-03-01** First change\n  **Trigger:** [cause:planned files:src/a.py] start\n"
      "  **Deferred:** [D-1-1 blocked_by:soak=7d cat:fix_tested files:src/a.py] tidy up\n\n")
E2 = "- **2026-03-10** Guard fired on a comment\n  **Trigger:** [cause:incident pattern:guard-x files:src/a.py] it happened\n\n"
E3 = "- **2026-03-20** Third change\n  **Trigger:** no annotation here, touching `src/a.py`\n\n"


def commit(repo, msg, when):
    env = {**os.environ, "GIT_COMMITTER_DATE": f"{when}T12:00:00+00:00", "GIT_AUTHOR_DATE": f"{when}T12:00:00+00:00"}
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m", msg], cwd=repo, check=True, capture_output=True, env=env)


def put(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def regen(repo):
    root, cfg = config.load(repo)
    put(repo, cfg["paths"]["causal_graph"], cg.to_text(cg.build(root, cfg)))


@pytest.fixture
def history(repo):
    """Three released units. The third skips its duties."""
    repo.configure(grammar={"adopted": "2026-01-01"}, compiler={"promotion_adopted": "2026-01-01"})
    put(repo, ".gitignore", "rig/reports/\n")
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "rig/rules/guard-x.md", RULE.format(occ="", body="**The rule.** Match the call, not the text."))
    put(repo, "docs/history/change-log.md", HEAD + E1)
    regen(repo)
    commit(repo, "first", "2026-03-01")
    put(repo, "src/a.py", "x = 2\n")
    put(repo, "rig/rules/guard-x.md", RULE.format(occ="2026-03-10", body="**The rule.** Match the call, not the text."))
    put(repo, "docs/history/change-log.md", HEAD + E2 + E1)
    regen(repo)
    commit(repo, "second", "2026-03-10")
    put(repo, "src/a.py", "x = 3\n")
    put(repo, "docs/history/change-log.md", HEAD + E3 + E2 + E1)          # the graph is NOT regenerated
    commit(repo, "third", "2026-03-20")
    return repo


def scorer(repo):
    return scorecard.Scorer(*config.load(repo))


def row_for(repo, text):
    s = scorer(repo)
    (e,) = s.select(text, False)
    return s.collect(e)


def bits(row, duty):
    return {b["bit"]: b["value"] for b in row["A"][duty]["bits"]}


# ------------------------------------------------------------------ scorecard

def test_a_unit_is_scored_from_the_artifacts_at_its_own_commit(history):
    row = row_for(history, "Guard fired")
    assert row["date"] == "2026-03-10" and row["commit_ts"].startswith("2026-03-10T12:00:00")
    assert bits(row, "grammar") == {"cause": True, "pattern": None, "files": True, "deferred_ids": None}
    assert bits(row, "two_strike") == {"guard-x:rule_exists": True, "guard-x:entry_date_in_occurrences": True,
                                       "guard-x:edges_built": True, "guard-x:promotion_state": True}
    assert bits(row, "plan") == {"plan_cited": None}                      # plans are not enforced
    assert bits(row, "gates") == {"gates_ran_at_commit": None}            # no run log on this machine
    assert bits(row, "generated") == {"graph_regenerated": True, "catalog_regenerated": None}
    assert row["adherence"]["k"] == row["adherence"]["n"] == 7 and row["adherence"]["ratio"] == 1.0
    assert row["C"]["edge_hit"] == {"cause": "incident", "channel": "costly"}
    assert row["C"]["rules_struck"][0]["rule"] == "guard-x" and row["C"]["rules_struck"][0]["strikes"] == 1
    assert row["C"]["deferrals"]["open"] == 1
    assert row["C"]["deferrals"]["came_true_as_costly_entry"] == [
        {"deferral": "D-1-1", "entry": "2026-03-10 Guard fired on a comment"}]
    d = row["D"]
    assert d["by_type"] == {"deferral": 1, "entry": 2, "rule": 1} and d["rules_struck"] == 1
    assert d["answerability"] == {"code_files_in_commit": 1, "with_prior_history": 1, "ratio": 1.0}


def test_a_null_bit_never_counts_and_a_miss_does(history):
    first = row_for(history, "First change")
    assert bits(first, "grammar")["deferred_ids"] is True and bits(first, "two_strike") == {"rule_compiled": None}
    third = row_for(history, "Third change")
    g = bits(third, "grammar")
    # A rule now implicates src/a.py, so the missing pattern: tag is a miss, not a blank.
    assert g == {"cause": False, "pattern": False, "files": False, "deferred_ids": None}
    assert bits(third, "generated")["graph_regenerated"] is False
    assert (third["adherence"]["k"], third["adherence"]["n"]) == (0, 4)


def test_later_edits_do_not_change_an_earlier_row(history):
    before = row_for(history, "Guard fired")
    put(history, "rig/rules/guard-x.md", RULE.format(occ="", body="rewritten"))       # erase the strike at HEAD
    regen(history)
    commit(history, "remediation", "2026-04-01")
    after = row_for(history, "Guard fired")
    assert after["fingerprint"] == before["fingerprint"]
    assert bits(after, "two_strike")["guard-x:entry_date_in_occurrences"] is True


def test_the_run_log_is_observed_here_and_stays_out_of_the_fingerprint(history):
    bare = row_for(history, "Guard fired")
    put(history, "rig/reports/checks.jsonl", "".join(json.dumps(r) + "\n" for r in [
        {"ts": "2026-03-05T09:00:00+00:00", "check": "python -m intellirig.causal_lint", "status": "fail", "seconds": 0.4},
        {"ts": "2026-03-10T11:59:00+00:00", "check": "python -m intellirig.causal_lint", "status": "pass", "seconds": 0.2},
        "not json"]))
    row = row_for(history, "Guard fired")
    assert bits(row, "gates") == {"gates_ran_at_commit": True, "release_checks_passed": None}
    here = row["B"]["observed_here"]
    assert here["gate_runs_in_window"] == 2 and here["gate_fails_by_check"] == {"python -m intellirig.causal_lint": 1}
    assert here["gate_fail_rate"] == 0.5 and here["median_seconds_level2"] is None
    assert row["fingerprint"] == bare["fingerprint"] and row["adherence"]["n"] == bare["adherence"]["n"] + 1
    assert bits(row_for(history, "First change"), "gates") == {"gates_ran_at_commit": None}   # before the log began
    assert bits(row_for(history, "Third change"), "gates")["gates_ran_at_commit"] is False


def released(repo, level2, title, when, before=""):
    """Commit an entry with `level2` as the release runs in the committed config."""
    repo.configure(grammar={"adopted": "2026-01-01"}, release={"level2": level2})
    put(repo, ".gitignore", "rig/reports/\n")
    put(repo, "src/a.py", f"x = '{when}'\n")
    put(repo, "docs/history/change-log.md",
        HEAD + f"- **{when}** {title}\n  **Trigger:** [cause:owner files:src/a.py] done\n\n" + before)
    commit(repo, title, when)
    return (repo / "docs/history/change-log.md").read_text()[len(HEAD):]


def ran(repo, *rows):
    put(repo, "rig/reports/checks.jsonl", "".join(json.dumps(
        {"ts": ts, "check": check, "status": status, "seconds": 30}) + "\n" for ts, check, status in rows))


def test_release_checks_are_scored_when_level_two_is_configured(repo):
    released(repo, [{"label": "suite", "cmd": "true"}], "Released", "2026-03-10")
    ran(repo, ("2026-03-10T11:58:00+00:00", "suite", "pass"))
    row = row_for(repo, "Released")
    assert bits(row, "gates")["release_checks_passed"] is True
    assert row["B"]["observed_here"]["median_seconds_level2"] == 30.0


def test_a_sharded_run_is_expected_as_its_shards(repo):
    released(repo, [{"label": "tests", "cmd": "true", "shards": 2}, {"label": "lint", "cmd": "true"}], "Sharded", "2026-03-10")
    ran(repo, ("2026-03-10T11:57:00+00:00", "tests [1/2]", "pass"), ("2026-03-10T11:57:00+00:00", "tests [2/2]", "pass"),
        ("2026-03-10T11:58:00+00:00", "lint", "pass"))
    row = row_for(repo, "Sharded")
    assert bits(row, "gates")["release_checks_passed"] is True
    (b,) = [b for b in row["A"]["gates"]["bits"] if b["bit"] == "release_checks_passed"]
    assert b["evidence"] == "2/2 level-2 run(s) passed within 10 min (tests: 2/2 shards)"
    assert row["B"]["observed_here"]["median_seconds_level2"] == 30.0          # shards count as level 2
    ran(repo, ("2026-03-10T11:57:00+00:00", "tests [1/2]", "pass"), ("2026-03-10T11:57:00+00:00", "tests [2/2]", "fail"),
        ("2026-03-10T11:58:00+00:00", "lint", "pass"))
    assert bits(row_for(repo, "Sharded"), "gates")["release_checks_passed"] is False   # one failing shard is a miss
    ran(repo, ("2026-03-10T11:57:00+00:00", "tests [1/2]", "pass"), ("2026-03-10T11:58:00+00:00", "lint", "pass"))
    assert bits(row_for(repo, "Sharded"), "gates")["release_checks_passed"] is False   # so is a missing one


def test_a_unit_is_held_to_the_release_runs_of_its_own_commit(repo):
    log = released(repo, [{"label": "suite", "cmd": "true"}], "Before lint", "2026-03-10")
    log = released(repo, [{"label": "suite", "cmd": "true"}, {"label": "lint", "cmd": "true"}], "After lint", "2026-03-20", log)
    log = released(repo, [{"label": "suite", "cmd": "true"}, {"label": "lint", "cmd": "true"}], "Next", "2026-03-25", log)
    ran(repo, ("2026-03-10T11:58:00+00:00", "suite", "pass"), ("2026-03-20T11:58:00+00:00", "suite", "pass"),
        ("2026-03-25T11:58:00+00:00", "suite", "pass"))
    assert bits(row_for(repo, "Before lint"), "gates")["release_checks_passed"] is True   # lint came later
    assert bits(row_for(repo, "After lint"), "gates")["release_checks_passed"] is True    # its own commit added lint
    assert bits(row_for(repo, "Next"), "gates")["release_checks_passed"] is False         # lint was due, and absent
    repo.configure(grammar={"adopted": "2026-01-01"})                                    # the working copy drops level 2
    assert bits(row_for(repo, "Next"), "gates")["release_checks_passed"] is False         # the commit still decides


def test_the_plan_duty_reads_the_plan_as_committed(repo):
    repo.configure(grammar={"adopted": "2026-01-01"}, plan={"enforce": True, "required_sections": ["Context", "Acceptance"]})
    plan = ("---\napproved:\n  by: t <t@example.com>\n  at: \"2026-03-01T10:00:00Z\"\n  message: go ahead\n---\n# P\n\n"
            "## Context\n\n## Acceptance\n\n| id | kind | status | workspace | steps | expected | evidence |\n"
            "|---|---|---|---|---|---|---|\n| M1 | manual | {} | app | click | works | |\n")
    put(repo, "docs/records/plans/p1-plan.md", plan.format("OPEN"))
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "docs/history/change-log.md", HEAD + "- **2026-03-02** Planned\n  **Trigger:** [cause:planned "
        "plan:docs/records/plans/p1-plan.md files:src/a.py] built\n\n")
    commit(repo, "one", "2026-03-02")
    put(repo, "src/b.py", "y = 1\n")
    put(repo, "docs/history/change-log.md", HEAD + "- **2026-03-03** Quick fix\n  **Trigger:** [cause:owner "
        "files:src/b.py] quick fix\n\n" + (repo / "docs/history/change-log.md").read_text()[len(HEAD):])
    commit(repo, "two", "2026-03-03")
    planned = bits(row_for(repo, "Planned"), "plan")
    assert planned == {"plan_cited": True, "approval_recorded": True, "required_sections": True,
                       "acceptance_well_formed": True, "acceptance_settled": False, "deferrals_picked_up": None}
    assert bits(row_for(repo, "Quick fix"), "plan") == {"plan_cited": False}
    put(repo, "docs/records/plans/p1-plan.md", plan.format("PASS"))                     # settled later, at HEAD
    commit(repo, "settle", "2026-03-04")
    assert bits(row_for(repo, "Planned"), "plan")["acceptance_settled"] is False        # the miss stays at its commit


def test_the_plan_duty_holds_only_while_plans_were_in_force(repo):
    # The commit that turns plans on was judged with them off; the next one was not.
    def change(title, when, rel):
        put(repo, rel, f"x = '{when}'\n")
        log = repo / "docs/history/change-log.md"
        before = log.read_text()[len(HEAD):] if log.exists() else ""
        put(repo, "docs/history/change-log.md", HEAD + f"- **{when}** {title}\n  **Trigger:** [cause:owner "
            f"files:{rel}] done\n\n" + before)
        commit(repo, title, when)

    repo.configure(grammar={"adopted": "2026-01-01"})
    change("Early", "2026-03-01", "src/a.py")
    repo.configure(grammar={"adopted": "2026-01-01"}, plan={"enforce": True})
    change("Plans on", "2026-03-02", "src/b.py")
    change("Unplanned", "2026-03-03", "src/c.py")
    for title, want in (("Early", None), ("Plans on", None), ("Unplanned", False)):
        (b,) = [b for b in row_for(repo, title)["A"]["plan"]["bits"] if b["bit"] == "plan_cited"]
        assert b["value"] is want, title
        if want is None:
            assert b["evidence"] == "plans were not enforced at the commit"


UNIT_PLAN = ("---\napproved:\n  by: t <t@example.com>\n  at: \"2026-03-01T10:00:00Z\"\n  message: go ahead\n---\n"
             "# P\n\n## Deferrals taken: {n}\n{taken}\n## Context\n\n## Acceptance\n")


def unit_history(repo, taken="", plan=True, pattern=False):
    """An entry that declares D-U-1 on src/a.py (and, with `pattern`, ties src/a.py to rule guard-x), a records
    commit, then a unit built in three commits: code in the first two, and a closing commit holding only the log."""
    repo.configure(grammar={"adopted": "2026-01-01"}, plan={"enforce": True})
    put(repo, ".gitignore", "rig/reports/\n")
    put(repo, "rig/rules/guard-x.md", RULE.format(occ="2026-03-01", body="**The rule.** Match the call."))
    put(repo, "src/a.py", "x = 1\n")
    tag = "incident pattern:guard-x" if pattern else "owner"
    put(repo, "docs/history/change-log.md", HEAD + f"- **2026-03-01** Base\n  **Trigger:** [cause:{tag} files:src/a.py] "
        "start\n  **Deferred:** [D-U-1 blocked_by:owner cat:fix_tested files:src/a.py] tidy up\n\n")
    regen(repo)
    commit(repo, "base", "2026-03-01")
    put(repo, "docs/records/notes.md", "records of the base unit\n")
    commit(repo, "base records", "2026-03-01")
    put(repo, "docs/records/plans/u-plan.md", UNIT_PLAN.format(n=1 if taken else 0, taken=taken))
    put(repo, "src/a.py", "x = 2\n")
    commit(repo, "unit: a", "2026-03-02")
    put(repo, "src/b.py", "y = 1\n")
    commit(repo, "unit: b", "2026-03-02")
    cite = "plan:docs/records/plans/u-plan.md " if plan else ""
    put(repo, "docs/history/change-log.md", HEAD + f"- **2026-03-03** Unit\n  **Trigger:** [cause:owner {cite}"
        "files:src/a.py,src/b.py] built\n  **Deferred:** [D-U-2 blocked_by:owner cat:fix_tested files:src/b.py] "
        "later\n\n" + (repo / "docs/history/change-log.md").read_text()[len(HEAD):])
    regen(repo)
    commit(repo, "unit: close", "2026-03-03")


def plan_bit(row, name):
    (b,) = [b for b in row["A"]["plan"]["bits"] + row["A"]["grammar"]["bits"] if b["bit"] == name]
    return b


def test_a_unit_owes_the_deferrals_on_the_code_of_every_commit_it_made(repo):
    unit_history(repo, taken="| D-U-1 | fix_tested |\n")
    b = plan_bit(row_for(repo, "Unit"), "deferrals_picked_up")
    assert b["value"] is True and b["evidence"].startswith("owed 1 of 1 on its files; took 1")   # D-U-2 came with the unit


def test_a_deferral_neither_taken_nor_left_is_a_miss_though_the_closing_commit_has_no_code(repo):
    unit_history(repo)
    assert plan_bit(row_for(repo, "Unit"), "deferrals_picked_up")["value"] is False


def test_code_in_earlier_commits_without_a_plan_is_a_miss(repo):
    unit_history(repo, plan=False)
    b = plan_bit(row_for(repo, "Unit"), "plan_cited")
    assert b["value"] is False and b["evidence"] == "2 code file(s) committed without a plan: token"


def test_a_unit_runs_from_the_previous_entry_to_its_own_and_the_first_is_its_own_commit(repo):
    put(repo, "src/z.py", "z = 1\n")
    commit(repo, "history before the harness", "2026-02-01")
    unit_history(repo, taken="| D-U-1 | fix_tested |\n")
    s = scorer(repo)
    (base,) = s.select("Base", False)
    (unit,) = s.select("Unit", False)
    subjects = lambda e: [scorecard._git(repo, "log", "-1", "--format=%s", c).strip() for c in s.unit_commits(e)]  # noqa: E731
    assert subjects(base) == ["base"]
    assert subjects(unit) == ["base records", "unit: a", "unit: b", "unit: close"]       # the records commit adds no code


def test_a_commit_is_scored_under_the_unit_its_subject_names(repo):
    """H-17, A2: a harness commit inside a product unit's window is not that unit's; a commit naming the unit
    counts though it falls before the previous entry; one naming nothing keeps the window."""
    repo.configure(grammar={"adopted": "2026-01-01"})
    put(repo, "src/early.py", "e = 1\n")
    commit(repo, "Phase 1.2: started early", "2026-03-01")
    put(repo, "docs/history/change-log.md", HEAD + "- **2026-03-01** Phase 1.1: Base\n  **Trigger:** [cause:owner "
        "files:src/a.py] start\n\n")
    put(repo, "src/a.py", "x = 1\n")
    regen(repo)
    commit(repo, "Phase 1.1: base", "2026-03-01")
    put(repo, "src/a.py", "x = 2\n")
    commit(repo, "Phase 1.2: a", "2026-03-02")
    put(repo, "rig/harness.txt", "h\n")
    commit(repo, "H-3: a harness fix", "2026-03-02")
    put(repo, "src/b.py", "y = 1\n")
    commit(repo, "no unit named", "2026-03-02")
    put(repo, "docs/history/change-log.md", HEAD + "- **2026-03-03** Phase 1.2: Unit\n  **Trigger:** [cause:owner "
        "files:src/a.py] built\n\n" + (repo / "docs/history/change-log.md").read_text()[len(HEAD):])
    regen(repo)
    commit(repo, "Phase 1.2: close", "2026-03-03")
    s = scorer(repo)
    (unit,) = s.select("Phase 1.2", False)
    subjects = [scorecard._git(repo, "log", "-1", "--format=%s", c).strip() for c in s.unit_commits(unit)]
    assert subjects == ["Phase 1.2: started early", "Phase 1.2: a", "no unit named", "Phase 1.2: close"]


def test_a_rule_on_a_file_an_earlier_commit_changed_expects_a_pattern(repo):
    unit_history(repo, taken="| D-U-1 | fix_tested |\n", pattern=True)
    b = plan_bit(row_for(repo, "Unit"), "pattern")
    assert b["value"] is False and "guard-x" in b["evidence"]


def test_the_librarian_duty_reads_the_catalogue_at_the_commit(repo):
    repo.configure(grammar={"adopted": "2026-01-01"})
    put(repo, "docs/history/change-log.md", "---\nlibrarian:\n  class: living\n---\n" + HEAD)
    put(repo, "docs/guide.md", "---\nlibrarian:\n  class: living\n---\n# Guide\n")
    librarian.write(*config.load(repo))
    commit(repo, "base", "2026-03-01")
    put(repo, "docs/guide.md", "---\nlibrarian:\n  class: living\n---\n# Guide\n\n[gone](missing.md)\n")
    put(repo, "docs/notes.md", "# Unclassified\n")
    put(repo, "docs/history/change-log.md", "---\nlibrarian:\n  class: living\n---\n" + HEAD +
        "- **2026-03-05** Docs\n  **Trigger:** [cause:planned files:docs/guide.md] wrote\n\n")
    librarian.write(*config.load(repo))
    commit(repo, "docs", "2026-03-05")
    row = row_for(repo, "Docs")
    assert bits(row, "librarian") == {"docs_classified": False, "records_have_as_of": None, "broken_links_not_up": False}
    assert bits(row, "generated")["catalog_regenerated"] is True


def test_rows_are_appended_once_and_records_are_gated(history):
    root, cfg = config.load(history)
    s = scorer(history)
    for e in s.select(None, True):
        row = s.collect(e)
        assert scorecard.append_row(root, cfg, row) is True
        assert scorecard.append_row(root, cfg, s.collect(e)) is False               # same fingerprint: a no-op
        scorecard.write_record(root, cfg, row)
    assert len(scorecard.load_series(root, cfg)) == 3 and scorecard.check(root, cfg) == []
    out = scorecard.trend(scorecard.load_series(root, cfg)).splitlines()
    assert out[1].startswith("2026-03-10   7/7  1.0") and "two_strike=4/4" in out[1] and out[2].startswith("2026-03-20   0/4")

    record = scorecard.record_path(root, cfg, s.select("Third change", False)[0]["id"])
    assert "| grammar (0/3) | cause | NO | no annotation |" in record.read_text()
    record.write_text(record.read_text().replace("| NO |", "| yes |"))              # improve the score by hand
    assert "differs from its series row" in scorecard.check(root, cfg)[0]
    record.unlink()
    put(history, "docs/records/scorecards/stray.md", "# Stray\n")
    problems = scorecard.check(root, cfg)
    assert any("is missing" in p for p in problems) and any("stray.md has no series row" in p for p in problems)


def test_a_changed_row_is_appended_beside_the_old_one(history):
    root, cfg = config.load(history)
    s = scorer(history)
    (e,) = s.select("Third change", False)
    scorecard.append_row(root, cfg, s.collect(e))
    history.configure(grammar={"adopted": "2026-06-01"}, compiler={"promotion_adopted": "2026-01-01"})
    root, cfg = config.load(history)
    s2 = scorer(history)
    assert scorecard.append_row(root, cfg, s2.collect(s2.select("Third change", False)[0])) is True
    rows = scorecard.load_series(root, cfg)
    assert len(rows) == 2 and rows[0]["adherence"]["n"] == 4 and rows[1]["adherence"]["n"] == 1
    assert scorecard.latest_rows(rows)[e["id"]]["fingerprint"] == rows[1]["fingerprint"]


def test_the_command_line_scores_writes_and_checks(history):
    env = {**os.environ, "PYTHONPATH": str(scorecard.Path(scorecard.__file__).resolve().parents[1])}
    run = lambda *a: subprocess.run([sys.executable, "-m", "intellirig.scorecard", *a], cwd=history, env=env,   # noqa: E731
                                    capture_output=True, text=True)
    assert "scorecards current (0 unit(s))" in run("--check").stdout
    out = run("--unit", "latest").stdout
    assert "Third change" in out and "NO  cause: no annotation" in out
    assert run("--all", "--write").stdout.count("appended") == 3
    assert run("--all", "--write").stdout.count("unchanged") == 3 and run("--check").returncode == 0
    assert run("--unit", "change").returncode == 1                            # two titles match
    assert "no change-log entry matches" in run("--unit", "zebra").stdout


def test_a_units_row_names_the_models_that_worked_on_it(repo):
    """H-26 A9: the models of the ledger lines the unit's commits carry, with their calls; a row scored before the
    ledger existed carries no models and reads as `unknown`."""
    repo.configure(grammar={"adopted": "2026-01-01"})
    put(repo, ".gitignore", "rig/reports/\n")
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "docs/history/change-log.md", HEAD + E1)
    regen(repo)
    commit(repo, "first", "2026-03-01")                                   # before the ledger: its commit carries no line
    _, cfg = config.load(repo)

    def session(models):
        with (repo / cfg["paths"]["sessions"]).open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"from": "2026-03-05T10:00:00Z", "to": "2026-03-05T11:00:00Z", "parent": None,
                                "agent": "claude-code", "agent_version": "unknown", "models": models,
                                "model_source": "transcript", "calls": 1, "refusals": {}, "asks": 0,
                                "gate_failures": 0}) + "\n")

    put(repo, "src/a.py", "x = 2\n")
    session({"model-a": {"calls": 5}})
    commit(repo, "the unit's first commit", "2026-03-05")
    put(repo, "src/a.py", "x = 3\n")
    session({"model-a": {"calls": 2}, "model-b": {"calls": 3}})
    put(repo, "docs/history/change-log.md", HEAD + E2 + E1)
    regen(repo)
    commit(repo, "second", "2026-03-10")

    old, new = row_for(repo, "First change"), row_for(repo, "Guard fired")
    assert new["models"] == {"model-a": 7, "model-b": 3} and new["mixed"] is True
    assert "models" not in old and "mixed" not in old and scorecard.row_models(old) == {"unknown": 0}
    assert "models unknown" in scorecard.print_row(old).splitlines()
    assert "models model-a (7 calls), model-b (3 calls) (mixed)" in scorecard.print_row(new).splitlines()
    assert "- models: model-a (7 calls), model-b (3 calls) (mixed)" in scorecard.render_record(new).splitlines()
    assert "- models:" not in scorecard.render_record(old)               # an old record renders as it was scored
    assert scorecard.fingerprint({**new, "models": {"model-a": 10}}) != new["fingerprint"]

    put(repo, "src/a.py", "x = 4\n")
    session({"model-b": {"calls": 4}})
    put(repo, "docs/history/change-log.md", HEAD + E3 + E2 + E1)
    commit(repo, "third", "2026-03-20")
    alone = row_for(repo, "Third change")
    assert alone["models"] == {"model-b": 4} and "mixed" not in alone      # one model: not mixed
    assert row_for(repo, "Guard fired")["fingerprint"] == new["fingerprint"]


def test_a10_the_story_and_the_status_page_say_what_each_model_cost(repo):
    """H-26 A10: a project that switched model between two releases. Three units on one model, then one on another."""
    from intellirig import status, story, test_runs
    repo.configure(grammar={"adopted": "2026-01-01"})
    put(repo, ".gitignore", "rig/reports/\n")
    put(repo, "rig/records/rulings.json", json.dumps({"rulings": [
        {"id": "a-ruling", "date": "2026-03-03", "ruling": "x"}, {"id": "another", "date": "2026-03-08", "ruling": "y"}]}))
    _, cfg = config.load(repo)
    log = [""]

    def unit(day, title, model, cause="planned", **line):
        put(repo, "src/a.py", f"x = '{title}'\n")
        with (repo / cfg["paths"]["sessions"]).open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"from": f"{day}T09:00:00Z", "to": f"{day}T17:00:00Z", "parent": None, "agent": "claude-code",
                                "agent_version": "1.0", "model_source": "transcript", "calls": 500, "refusals": {},
                                "asks": 1, "gate_failures": 0,
                                "models": {model: {"calls": 10, "input": 100, "output": 50, "cache_read": 800,
                                                   "cache_write": 100}}, **line}) + "\n")
        log[0] = f"- **{day}** {title}\n  **Trigger:** [cause:{cause} files:src/a.py] built\n\n" + log[0]
        put(repo, "docs/history/change-log.md", HEAD + log[0])
        regen(repo)
        commit(repo, title, day)
        root, now = config.load(repo)
        s = scorecard.Scorer(root, now)
        assert scorecard.append_row(root, now, s.collect(s.select(title, False)[0]))

    unit("2026-03-02", "Unit one", "model-a", refusals={"rule-x": 2}, gate_failures=1, context_peak=1000,
         compactions={"auto": 1})
    unit("2026-03-04", "Unit two", "model-a", cause="incident", refusals={"rule-x": 1, "rule-y": 1}, asks=2,
         context_peak=3000, compactions={"auto": 1, "manual": 1})
    put(repo, "src/b.py", "y = 1\n")
    commit(repo, 'a commit under a waiver\n\nWaived-by: The owner "go on"', "2026-03-05")
    unit("2026-03-06", "Unit three", "model-a", asks=0)
    unit("2026-03-10", "Unit four", "model-b")

    root, cfg = config.load(repo)
    d = story.collect(root, cfg, now="2026-03-20")
    assert d["models"] == [{"date": day, "models": {model: 10}} for day, model in (
        ("2026-03-02", "model-a"), ("2026-03-04", "model-a"), ("2026-03-06", "model-a"), ("2026-03-10", "model-b"))]
    assert [(r["date"], r["title"]) for r in d["releases"]] == [
        ("2026-03-02", "Unit one"), ("2026-03-04", "Unit two"), ("2026-03-06", "Unit three"), ("2026-03-10", "Unit four")]
    a, b = d["model_cost"]
    rows = scorecard.latest_rows(scorecard.load_series(root, cfg))
    mine = [r for r in rows.values() if "model-a" in r["models"]]
    assert (a["model"], a["units"], a["few"], a["window"]) == ("model-a", 3, False, ["2026-03-02", "2026-03-06"])
    assert a["adherence"] == {"k": sum(r["adherence"]["k"] for r in mine), "n": sum(r["adherence"]["n"] for r in mine),
                              "units": 3} and a["adherence"]["n"] > 0
    assert a["drift"] == {"refusals": 4, "calls": 1500, "per_1000": 2.7, "by_rule": {"rule-x": 3, "rule-y": 1},
                          "gate_failures": 1, "commits": 3, "per_commit": 0.33}
    assert a["rework"] == {"incidents": 1, "units": 3}
    # A ruling and a waiver count toward the unit that closed next: 03-03 to unit two, 03-05 to unit three.
    assert a["decisions"] == {"approvals": 0, "rulings": 1, "waivers": 1, "asks": 3, "total": 5, "changes": 3,
                              "per_change": 1.7}
    assert a["tokens"] == {"total": 3150, "input": 300, "output": 150, "cache_read": 2400, "cache_write": 300,
                           "changes": 3, "per_change": 1050, "cache_share": 0.8, "context_peak": 3000,
                           "compactions": 3, "compactions_per_unit": 1.0}
    assert (b["model"], b["units"], b["few"]) == ("model-b", 1, True)
    assert b["decisions"]["rulings"] == 1 and "context_peak" not in b["tokens"] and "compactions" not in b["tokens"]
    assert "dollars" not in a and "dollars" not in b                     # no tier 3 run reported any

    text = story.summary(d)
    block = text[text.index("  model-a  (2026-03-02 to 2026-03-06; 3 unit(s))"):text.index("  model-b  ")]
    order = [block.index(name) for name in ("adherence ", "drift caught ", "rework ", "human decisions ", "tokens ")]
    assert order == sorted(order) and "dollars" not in text
    assert "drift caught     4 refusal(s) in 1,500 call(s) (2.7 per 1,000): rule-x 3, rule-y 1; 1 gate failure(s) in 3 commit(s) (0.33 per commit)" in block
    assert ("tokens           3,150 over 3 accepted change(s) (1,050 each), 80% of what was sent read from cache; "
            "largest context 3,000; 3 compaction(s) (1.0 per unit)") in block
    assert "  model-b  (2026-03-10 to 2026-03-10; 1 unit(s), too few to compare)" in text
    page = story.render(d)
    assert 'id="bands"' in page and "modelBands($(\"bands\"),upto)" in page and 'class="band"' in page
    assert 'id="mcost"' in page and "What each model cost in judgment" in page and "too few to compare" in page
    assert json.dumps(d["models"], separators=(",", ":")) in page

    st = status.collect(root, cfg)
    shown = st["sections"]["models"]["rows"]
    assert [(r["model"], r["few"]) for r in shown] == [("model-a", False), ("model-b", True)]
    assert [name for name, _ in shown[0]["figures"]] == ["model", "adherence", "drift caught", "rework",
                                                        "human decisions", "tokens"]
    assert "  model       model-a  (2026-03-02 to 2026-03-06; 3 unit(s)); adherence: " in status.summary(st)
    html = status.render(st)
    assert "What each model cost in judgment" in html and "Too few to compare" in html and "model-b" in html

    # Dollars appear only when a tier 3 run reported them, and with the runs they were counted over.
    test_runs.append(root, cfg, {"run": "tier3-1", "tier": 3, "matrix": {"models": {
        "model-a": {"runs": 3, "passed": 3, "cost_usd": 1.25}, "model-b": {"runs": 3, "passed": 2}}}})
    a, b = story.collect(root, cfg, now="2026-03-20")["model_cost"]
    assert a["dollars"] == {"usd": 1.25, "runs": 3} and "dollars" not in b
    assert "dollars          $1.25 over 3 tier 3 run(s), as the runs reported" in "\n".join(story.cost_text(a))


# -------------------------------------------------------------------- oracles

def names(found):
    return sorted({f["oracle"] for f in found})


def test_a_clean_repository_has_no_disagreements(repo):
    put(repo, "docs/history/change-log.md", HEAD)
    regen(repo)
    assert oracles.sweep(*config.load(repo)) == []


def test_each_oracle_reports_its_disagreement(history):
    root, cfg = config.load(history)
    found = oracles.sweep(root, cfg)
    stale = [f for f in found if f["oracle"] == "generated_store_freshness"]
    assert [(f["triage"], f["detail"]) for f in stale] == [("AUTO", "rig/records/causal-graph.json is behind its sources")]
    called = [f for f in found if f["oracle"] == "called_deferral_unsettled"]
    assert called[0]["detail"].startswith("D-1-1:") and "soak 7d elapsed" in called[0]["evidence"]

    put(history, "rig/rules/guard-x.md", RULE.format(occ="2026-03-10, 2026-03-11",
                                                     body="Strike 3 was the worst. See `other-rule` strike 9."))
    found = oracles.sweep(root, cfg)
    prose = [f for f in found if f["oracle"] == "prose_vs_data"]
    assert prose[0]["detail"] == "guard-x: the prose states strike 3, occurrences lists 2"      # 9 is another rule's
    due = [f for f in found if f["oracle"] == "rule_due_for_promotion"]
    assert due[0]["triage"] == "ASK" and due[0]["detail"].startswith("guard-x: 2 strikes and still prose")


def test_duty_misses_come_from_the_series_and_skip_the_run_log_duty(history):
    root, cfg = config.load(history)
    put(history, "rig/reports/checks.jsonl", json.dumps(
        {"ts": "2026-03-01T00:00:00+00:00", "check": "x", "status": "pass", "seconds": 1}) + "\n")
    s = scorer(history)
    for e in s.select(None, True):
        scorecard.append_row(root, cfg, s.collect(e))
    missed = [f["detail"] for f in oracles.duty_vs_artifact(root, cfg)]
    third = s.select("Third change", False)[0]["id"].removeprefix("entry:")
    assert missed == [f"2026-03-20 {third}: grammar.{b}" for b in ("cause", "pattern", "files")] + \
        [f"2026-03-20 {third}: generated.graph_regenerated"]


def test_documented_examples_must_parse_and_placeholders_are_skipped(repo):
    put(repo, "docs/grammar.md", "Write `[cause:incident pattern:x]` or `[cause:<class>]`, never `[cause:vibes]`.\n"
        "`[D-1-1 blocked_by:soak=7d cat:ops]` and `[D-1-2 blocked_by:mood cat:ops]`.\n")
    repo.configure(oracles={"example_docs": ["docs/grammar.md", "docs/absent.md"]})
    found = [f["detail"] for f in oracles.documented_examples_parse(*config.load(repo))]
    assert len(found) == 3 and "[cause:vibes] names a cause the grammar does not accept" in found[0]
    assert "D-1-2 uses blocked_by:mood" in found[1] and "docs/absent.md: listed" in found[2]


def test_a_project_command_that_fails_is_a_finding_and_a_crash_is_too(repo, monkeypatch):
    ok = f'"{sys.executable}" -c "print(1)"'
    bad = f'"{sys.executable}" -c "import sys; print(\'counts differ: 3 vs 4\'); sys.exit(2)"'
    repo.configure(oracles={"commands": [{"name": "a", "cmd": ok}, {"name": "ledger-vs-db", "cmd": bad, "triage": "ASK"},
                                         {"name": "gone", "cmd": "no-such-binary-xyz"}]})
    root, cfg = config.load(repo)
    found = oracles.project_commands(root, cfg)
    assert [(f["oracle"], f["triage"], f["evidence"]) for f in found][0] == ("command:ledger-vs-db", "ASK", "counts differ: 3 vs 4")
    assert found[1]["oracle"] == "command:gone" and "could not start" in found[1]["evidence"]

    def boom(root, cfg):
        raise RuntimeError("store unreadable")
    monkeypatch.setattr(oracles, "ORACLES", (boom,))
    assert oracles.sweep(root, cfg) == [oracles.finding("boom", "PROPOSE", "oracle crashed: RuntimeError: store unreadable")]


def test_config_refuses_a_malformed_oracle_command(repo):
    repo.configure(oracles={"commands": [{"name": "a", "cmd": "x", "triage": "MAYBE"}]})
    with pytest.raises(config.ConfigError, match=r"oracles.commands\[0\]"):
        config.load(repo)


def test_the_clock_starts_at_first_sight_and_cannot_be_reset(history):
    root, cfg = config.load(history)
    found = oracles.sweep(root, cfg)
    recs = oracles.record_findings(root, cfg, found, now="2026-04-01")
    assert all(r["first_seen"] == "2026-04-01" for r in recs.values())
    recs = oracles.record_findings(root, cfg, found, now="2026-04-06")                # sweeping again
    assert all(r["first_seen"] == "2026-04-01" and r["last_seen"] == "2026-04-06" for r in recs.values())
    assert oracles.stale(root, cfg, recs, now="2026-04-07") == []
    rows = oracles.open_findings(root, cfg, recs, now="2026-04-07")
    assert {r["days_left"] for r in rows} == {1} and len(rows) == len(found) == 2
    assert len(oracles.stale(root, cfg, recs, now="2026-04-08")) == 2

    regen(history)                                                                    # one finding is fixed
    recs = oracles.record_findings(root, cfg, oracles.sweep(root, cfg), now="2026-04-08")
    assert [r["oracle"] for r in recs.values()] == ["called_deferral_unsettled"]
    put(history, "docs/history/change-log.md", (history / "docs/history/change-log.md").read_text() + "\n")
    put(history, "docs/history/change-log.md", HEAD + "- **2026-04-09** New\n  **Trigger:** [cause:planned] x\n\n" + E3 + E2 + E1)
    recs = oracles.record_findings(root, cfg, oracles.sweep(root, cfg), now="2026-04-09")
    back = next(r for r in recs.values() if r["oracle"] == "generated_store_freshness")
    assert back["first_seen"] == "2026-04-09"                                         # it came back: a new finding


def test_an_acknowledged_finding_stays_in_the_sweep_and_leaves_the_deadline(history):
    root, cfg = config.load(history)
    recs = oracles.record_findings(root, cfg, oracles.sweep(root, cfg), now="2026-04-01")
    key = next(k for k, r in recs.items() if r["oracle"] == "called_deferral_unsettled")
    added, unknown = oracles.acknowledge(root, cfg, recs, [key, "feedfacefeedface"], "shipped record", now="2026-04-02")
    assert (added, unknown) == (1, ["feedfacefeedface"])
    ack = json.loads((history / "rig/records/oracle-acknowledgements.json").read_text())["acknowledged"][0]
    assert ack["reason"] == "shipped record" and ack["first_seen"] == "2026-04-01" and ack["acknowledged_on"] == "2026-04-02"
    assert [r["oracle"] for r in oracles.stale(root, cfg, recs, now="2026-05-01")] == ["generated_store_freshness"]
    assert len(oracles.sweep(root, cfg)) == 2                                         # still reported
    added, _ = oracles.acknowledge(root, cfg, recs, [], "all history", now="2026-05-01")   # no key: everything overdue
    assert added == 1 and oracles.stale(root, cfg, recs, now="2026-06-01") == []
    (history / "rig/records/oracle-acknowledgements.json").write_text("{broken")
    with pytest.raises(json.JSONDecodeError):
        oracles.load_acks(root, cfg)                                                  # never read as "none"


def test_a_release_does_not_ship_on_an_oracle_finding_past_its_deadline(history, monkeypatch, capsys):
    """H-17, A5: the default release run `rig init` writes, run as a release runs it."""
    from intellirig import gates, init

    monkeypatch.chdir(history)
    monkeypatch.setenv("PYTHONPATH", str(Path(init.__file__).resolve().parents[1]))
    monkeypatch.delenv("RIG_ALLOW_STALE_ORACLES", raising=False)
    root, cfg = config.load(history)
    assert oracles.main(["--record"], env={}) == 0                             # findings recorded today
    ledger = history / "rig/reports/oracle-findings.jsonl"
    ledger.write_text(ledger.read_text().replace(oracles._today(None), "2026-01-01"))
    history.configure(grammar={"adopted": "2026-01-01"}, compiler={"promotion_adopted": "2026-01-01"},
                      release={"level2": init.default_release_runs({"mcp_servers": {}})})
    monkeypatch.setenv("RIG_FULL", "1")
    capsys.readouterr()
    assert gates.Runner(*config.load(history)).main() == 1
    out = capsys.readouterr().out
    assert "FAIL oracles due" in out and "past the 7-day deadline" in out
    assert "waived only by the owner: RIG_ALLOW_STALE_ORACLES=1" in out
    monkeypatch.setenv("RIG_ALLOW_STALE_ORACLES", "1")
    assert gates.Runner(*config.load(history)).main() == 0
    runs = [json.loads(ln) for ln in (history / "rig/reports/checks.jsonl").read_text().splitlines()]
    assert "WAIVED by RIG_ALLOW_STALE_ORACLES=1" in [r for r in runs if r["check"] == "oracles due"][-1]["detail"]


def test_due_fails_past_the_deadline_and_the_waiver_is_loud(history, monkeypatch, capsys):
    monkeypatch.chdir(history)
    root, cfg = config.load(history)
    assert oracles.main(["--due"], env={}) == 0 and "no oracle finding older than 7d (2 recorded)" in capsys.readouterr().out
    ledger = history / "rig/reports/oracle-findings.jsonl"
    ledger.write_text(ledger.read_text().replace(oracles._today(None), "2026-01-01"))
    assert oracles.main(["--due"], env={}) == 1
    assert "2 oracle finding(s) past the 7-day deadline" in capsys.readouterr().out
    assert oracles.main(["--due"], env={"RIG_ALLOW_STALE_ORACLES": "1"}) == 0
    assert "WAIVED by RIG_ALLOW_STALE_ORACLES=1" in capsys.readouterr().out
    assert oracles.main(["--acknowledge"], env={}) == 1 and "needs --reason" in capsys.readouterr().out
    assert oracles.main(["--open"], env={}) == 0 and "OVERDUE" in capsys.readouterr().out
    assert oracles.main(["--acknowledge", "--reason", "history"], env={}) == 0
    assert oracles.main(["--due"], env={}) == 0
    assert oracles.main(["--acks"], env={}) == 0 and "2 acknowledged finding(s)" in capsys.readouterr().out
    assert oracles.main([], env={}) == 0 and "2 disagreement(s) across 8 oracles" in capsys.readouterr().out


def test_the_scorecard_carries_the_oracle_counts_as_observed_here(history):
    row = row_for(history, "Guard fired")
    assert row["B"]["observed_here"]["oracles_as_of_now"] == {
        "disagreements": 2, "by_oracle": {"called_deferral_unsettled": 1, "generated_store_freshness": 1},
        "by_triage": {"AUTO": 1, "PROPOSE": 1}}


# ------------------------------------------------------------------- receipts

def test_receipts_count_the_record_at_the_as_of_commit(history):
    root, cfg = config.load(history)
    s = scorer(history)
    for e in s.select(None, True):
        scorecard.append_row(root, cfg, s.collect(e))
    put(history, "rig/records/rulings.json", json.dumps({"rulings": [
        {"id": "r1", "date": "2026-03-15", "ruling": "x"}, {"id": "r2", "date": "2026-05-01", "ruling": "y"}]}))
    commit(history, "rulings", "2026-03-21")
    r = receipts.build(root, cfg)
    assert (r["as_of"], r["changes"], r["releases"]) == ("2026-03-21", 4, 3)
    assert (r["weeks_with_work"], r["weeks_spanned"]) == (3, 4) and r["percent"]["continuity"] == 75
    assert r["rules"] == 1 and r["by_origin"] == {"ruled": 1} and r["corrections"] == 1 and r["rulings"] == 1
    assert r["discipline"] == {"k": 11, "n": 15, "units": 3} and r["percent"]["discipline"] == 73
    assert r["integrity"] is None and r["verification"] == {"passed": 0, "rows": 0}
    assert r["score"] == 74 and r["score_excludes"] == ["integrity", "verification"]     # named, never zeroed
    assert r["strikes_by_origin"] == {"ruled": 1}
    text = receipts.render(r)
    assert "mistakes      1 dated strike(s) on rules: ruled 1" in text and "corrections   1 of those are on rules the owner ruled" in text
    assert "integrity     not measured: no run log on this machine" in text and "score         74%, excluding" in text

    early = receipts.build(root, cfg, "2026-03-05")
    assert (early["changes"], early["releases"], early["corrections"], early["rulings"]) == (1, 1, 0, 0)
    assert early["discipline"]["units"] == 1
    assert receipts.build(root, cfg, "2020-01-01")["commit"] is None


def test_verification_and_integrity_are_measured_when_their_records_exist(history):
    put(history, "docs/records/plans/p-plan.md", "# P\n\n## Acceptance\n\n| id | kind | status | workspace | steps | expected | evidence |\n"
        "|---|---|---|---|---|---|---|\n| A1 | auto | PASS | ci | run | green | |\n| M1 | manual | PASS | app | click | ok | |\n"
        "| M2 | manual | OPEN (looked fine, PASS on staging) | app | click | ok | |\n"
        "| M3 | manual | N/A | app | click | ok | deferred under D-p-1 |\n")
    commit(history, "plan", "2026-03-22")
    put(history, "rig/reports/checks.jsonl", "".join(json.dumps(
        {"ts": ts, "check": "x", "status": "pass", "seconds": 1}) + "\n" for ts in
        ("2026-03-10T12:00:30+00:00", "2026-03-22T12:04:00+00:00")))
    r = receipts.build(*config.load(history))
    assert r["verification"] == {"passed": 1, "rows": 2}                 # the exact cell, and blocking kinds only
    assert r["integrity"] == {"covered": 2, "commits": 3}                # the first commit pre-dates the log
    assert r["plans"] == 1 and r["score_excludes"] == ["discipline"]


def test_receipts_read_dates_in_utc_and_count_plan_rulings(history):
    """Found on a first live unit: a commit made in the evening, west of UTC, left out the entry it carried."""
    import os
    import subprocess
    put(history, "docs/records/plans/q-plan.md", "---\nname: q-plan\napproved:\n  by: t <t@example.com>\n"
        "  at: '2026-04-02T03:00:00Z'\n  message: yes, build it\namendments:\n  '1':\n    by: t <t@example.com>\n"
        "    at: '2026-04-02T03:10:00Z'\n    message: later\n    kind: deferred\n    iou: D-q-1\n---\n# Q\n")
    subprocess.run(["git", "add", "-A"], cwd=history, check=True)
    stamp = "2026-04-01T19:30:00-08:00"                                   # the 2nd of April in UTC
    subprocess.run(["git", "commit", "-qm", "evening"], cwd=history, check=True,
                   env={**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})
    r = receipts.build(*config.load(history))
    assert r["as_of"] == "2026-04-02" and r["rulings"] == 2              # the approval and the amendment's ruling


# --------------------------------------------------- H-18: the documentary duties, and recurrence after compiling

AUDIT_BLOCK = """# U-1: audit

### Do-not-repeat lookup

<!-- lookup:auto:start -->
```
src/a.py:
  [RULE ] guard-x (1 strikes, prose): d
{more}```

| rule | applied how |
|---|---|
| `guard-x` | {answer} |
<!-- lookup:auto:end -->
"""


def _documented_unit(repo, date, audit, release=None):
    repo.configure(grammar={"adopted": "2026-01-01", "lookup_from": "2026-03-05"}, **({"release": release} if release else {}))
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "src/b.py", "y = 1\n")
    put(repo, "rig/rules/guard-x.md", RULE.format(occ="", body="**The rule.** Match the call, not the text."))
    if audit is not None:
        put(repo, "docs/records/audits/u-1.md", audit)
    put(repo, "docs/history/change-log.md", HEAD + f"- **{date}** Unit one\n  **Trigger:** [cause:planned "
        "files:src/a.py,src/b.py audit:docs/records/audits/u-1.md] the work\n\n")
    regen(repo)
    commit(repo, "U-1: the work", date)
    return bits(row_for(repo, "Unit one"), "record")


@pytest.mark.parametrize("date,audit,want", [
    ("2026-03-10", None, {"audit_present": False, "lookup_complete": None, "rules_read_answered": None}),
    ("2026-03-10", AUDIT_BLOCK.format(more="", answer="applied"),
     {"audit_present": True, "lookup_complete": False, "rules_read_answered": True}),
    ("2026-03-10", AUDIT_BLOCK.format(more="src/b.py: none\n", answer=""),
     {"audit_present": True, "lookup_complete": True, "rules_read_answered": False}),
    ("2026-03-10", AUDIT_BLOCK.format(more="src/b.py: none\n", answer="applied"),
     {"audit_present": True, "lookup_complete": True, "rules_read_answered": True}),
    ("2026-03-01", None, {"audit_present": None, "lookup_complete": None, "rules_read_answered": None}),
])
def test_card_a_scores_the_audit_record_and_its_lookup(repo, date, audit, want):
    """A11. With no `release.docs_sweep_from`, the sweep bit (H-20, Amendment 1) is not scored."""
    assert _documented_unit(repo, date, audit) == {**want, "docs_swept": None}


SWEPT = """
## Documentation sweep

| document | result |
|---|---|
| `README.md` | current |

Result: no document needed a change
"""


@pytest.mark.parametrize("date,sweep,want", [
    ("2026-03-10", SWEPT, True),
    ("2026-03-10", "", False),
    ("2026-03-10", SWEPT.replace("current |", "updated |"), False),          # "no change" beside an updated row
    ("2026-03-01", "", None),
])
def test_a61_the_scorecard_scores_the_documentation_sweep(repo, date, sweep, want):
    """A61 (H-20, Amendment 1, item 9): judged by the release check's own function; null before the start day."""
    audit = AUDIT_BLOCK.format(more="src/b.py: none\n", answer="applied") + sweep
    got = _documented_unit(repo, date, audit, release={"docs_sweep_from": "2026-03-05"})["docs_swept"]
    assert got is want
    if want is False:
        why = next(b["evidence"] for b in row_for(repo, "Unit one")["A"]["record"]["bits"] if b["bit"] == "docs_swept")
        assert "Documentation sweep" in why or "Result:" in why


def test_h28_a8_the_scorecard_scores_an_undescribed_changed_file_as_a_miss(repo):
    """H-28, decision 13: `docs_swept` is judged by the release check's own function, the cover included."""
    audit = AUDIT_BLOCK.format(more="src/b.py: none\n", answer="applied") + SWEPT
    release = {"docs_sweep_from": "2026-03-05", "docs_cover": ["src/*.py"], "docs_describe": {"README.md": ["src/b.py"]}}
    assert _documented_unit(repo, "2026-03-10", audit, release=release)["docs_swept"] is False
    why = next(b["evidence"] for b in row_for(repo, "Unit one")["A"]["record"]["bits"] if b["bit"] == "docs_swept")
    assert "this change touches `src/a.py`, which no document describes" in why


def test_card_c_counts_recurrence_after_the_rule_was_compiled(repo):
    """A12: struck twice before its file was added, once after."""
    repo.configure(grammar={"adopted": "2026-01-01"})
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "docs/history/change-log.md", HEAD + E1)
    commit(repo, "first", "2026-03-01")
    put(repo, "rig/rules/guard-x.md", RULE.format(occ='"2026-03-02", "2026-03-10"', body="**The rule.** x"))
    commit(repo, "the rule is compiled", "2026-03-15")
    put(repo, "rig/rules/guard-x.md", RULE.format(occ='"2026-03-02", "2026-03-10", "2026-03-20"', body="**The rule.** x"))
    put(repo, "docs/history/change-log.md", HEAD + E2.replace("2026-03-10", "2026-03-20") + E1)
    regen(repo)
    commit(repo, "it struck again", "2026-03-20")
    (struck,) = row_for(repo, "Guard fired")["C"]["rules_struck"]
    assert struck["compiled"] == "2026-03-15"
    assert (struck["recurrences_after_first"], struck["recurrences_after_compile"]) == (2, 1)
    assert struck["refused_after_compile"] == 0


def test_h28_a17_card_c_counts_a_refused_strike_apart_from_one_that_got_through(repo):
    """H-28, decision 32: after the rule was compiled it struck twice; its check refused one of the two."""
    repo.configure(grammar={"adopted": "2026-01-01"})
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "docs/history/change-log.md", HEAD + E1)
    commit(repo, "first", "2026-03-01")
    put(repo, "rig/rules/guard-x.md", RULE.format(occ='"2026-03-02", "2026-03-10"', body="**The rule.** x"))
    commit(repo, "the rule is compiled", "2026-03-15")
    put(repo, "rig/rules/guard-x.md",
        RULE.format(occ='"2026-03-02", "2026-03-10", "2026-03-18", "2026-03-20"', body="**The rule.** x")
        .replace("occurrences:", 'refused: ["2026-03-18"]\noccurrences:'))
    put(repo, "docs/history/change-log.md", HEAD + E2.replace("2026-03-10", "2026-03-20") + E1)
    regen(repo)
    commit(repo, "tried once and refused, then it got through", "2026-03-20")
    (struck,) = row_for(repo, "Guard fired")["C"]["rules_struck"]
    assert (struck["recurrences_after_compile"], struck["refused_after_compile"]) == (1, 1)


def test_missed_pickup_finds_what_a_closed_unit_passed_over(repo):
    """A14."""
    repo.configure(grammar={"adopted": "2026-01-01", "lookup_from": "2026-03-01"})
    for f in ("src/a.py", "src/b.py", "src/c.py"):
        put(repo, f, "x = 1\n")
    put(repo, "docs/records/plans/unit-7-plan.md", "# Unit 7\n\n## Deferrals taken: NONE\n\n## Deferrals on the path: NONE\n")
    put(repo, "docs/history/change-log.md", HEAD
        + "- **2026-03-10** Unit 7\n  **Trigger:** [cause:planned plan:docs/records/plans/unit-7-plan.md "
          "files:src/a.py,src/b.py] done\n\n"
        + "- **2026-02-01** Earlier\n  **Trigger:** [cause:planned files:src/a.py] start\n"
          "  **Deferred:** [D-1-1 blocked_by:owner cat:fix_tested files:src/a.py] tidy the parser;\n"
          "  [D-1-2 blocked_by:owner cat:decision files:src/c.py] the same flag is read in src/b.py\n\n")
    root, cfg = config.load(repo)
    found = oracles.missed_pickup(root, cfg)
    ask = [f for f in found if f["triage"] == "ASK"]
    propose = [f for f in found if f["triage"] == "PROPOSE"]
    assert len(ask) == 1 and "D-1-1" in ask[0]["detail"] and "Unit 7" in ask[0]["detail"]
    assert len(propose) == 1 and "D-1-2 names src/b.py" in propose[0]["detail"]
    repo.configure(grammar={"adopted": "2026-01-01", "lookup_from": "2026-03-11"})
    assert [f for f in oracles.missed_pickup(*config.load(repo)) if f["triage"] == "ASK"] == []


def test_h38_missed_pickup_reads_a_whole_path_not_the_end_of_a_longer_one(repo):
    """H-38, decision 10. The first deferral's words are D-H-28-18's as this repository's log records them: they
    name `adapters/README.md`, which is in its files:, and a unit changed `README.md`. The old match found the
    shorter path inside the longer one and reported a file the deferral never named."""
    repo.configure(grammar={"adopted": "2026-01-01", "lookup_from": "2026-03-01"})
    for f in ("README.md", "adapters/README.md", "src/c.py"):
        put(repo, f, "x = 1\n")
    put(repo, "docs/records/plans/unit-7-plan.md", "# Unit 7\n\n## Deferrals taken: NONE\n\n## Deferrals on the path: NONE\n")
    put(repo, "docs/history/change-log.md", HEAD
        + "- **2026-03-10** Unit 7\n  **Trigger:** [cause:planned plan:docs/records/plans/unit-7-plan.md "
          "files:README.md] done\n\n"
        + "- **2026-02-01** Earlier\n  **Trigger:** [cause:planned files:src/c.py] start\n"
          "  **Deferred:** [D-1-1 blocked_by:owner cat:decision files:adapters/README.md] `adapters/README.md` says "
          "Cursor's is the only hook contract of the three that lets a failed hook block; the Claude Code adapter "
          "sets `onFailure` on its own hook. Settling it needs each vendor's documentation read.\n"
          "  [D-1-2 blocked_by:owner cat:decision files:src/c.py] the command is the one in README.md.\n\n")
    propose = [f for f in oracles.missed_pickup(*config.load(repo)) if f["triage"] == "PROPOSE"]
    assert [f["detail"] for f in propose] == [
        "D-1-2 names README.md in its text, which a unit changed, without it in files:"]


def test_h40_a13_a_deferral_declared_by_a_later_entry_of_the_day_was_not_open_when_the_unit_closed(repo):
    """H-40, A13 (Amendment 2). Two units of one day: the later entry, the one higher in the log, declares a
    deferral on the earlier unit's files. Read by the day alone it was "open when the unit closed", a miss that
    never happened (this repository's H-23 and H-24, both of 2026-12-13). The log's order tells them apart."""
    repo.configure(grammar={"adopted": "2026-01-01", "lookup_from": "2026-03-01"})
    for f in ("src/a.py", "src/b.py", "src/c.py"):
        put(repo, f, "x = 1\n")
    put(repo, "docs/records/plans/unit-7-plan.md", "# Unit 7\n\n## Deferrals taken: NONE\n\n## Deferrals on the path: NONE\n")
    unit = ("- **{day}** Unit 7\n  **Trigger:** [cause:planned plan:docs/records/plans/unit-7-plan.md "
            "files:src/a.py,src/b.py] done\n\n")
    declares = ("- **{day}** Unit 8\n  **Trigger:** [cause:planned files:src/c.py] the next unit\n"
                "  **Deferred:** [D-8-1 blocked_by:owner cat:fix_tested files:src/a.py] the record of a commit made again\n\n")

    def asked(*entries):
        put(repo, "docs/history/change-log.md", HEAD + "".join(entries))
        return [f["detail"] for f in oracles.missed_pickup(*config.load(repo)) if f["triage"] == "ASK"]

    same = "2026-03-10"
    # The declaring entry is the later of the day: above the unit's in the log.
    assert asked(declares.format(day=same), unit.format(day=same)) == []
    # It is the earlier of the day: the deferral was open when the unit closed, and its plan gave it no row.
    [found] = asked(unit.format(day=same), declares.format(day=same))
    assert found.startswith("D-8-1 was open on src/a.py when 2026-03-10 Unit 7 closed")
    # A day apart, in either order, as before.
    assert asked(declares.format(day="2026-03-11"), unit.format(day=same)) == []
    [before] = asked(unit.format(day=same), declares.format(day="2026-03-09"))
    assert before.startswith("D-8-1 was open on src/a.py when 2026-03-10 Unit 7 closed")


def test_h38_a_path_is_named_whole_or_not_at_all():
    """H-38, decision 10: the forms a deferral's words give a path in, and the longer paths that hold it."""
    named = ["the flag is read in src/b.py", "It is src/b.py.", "see `src/b.py`", "(src/b.py)", "[src/b.py]",
             "src/b.py, then the rest", "src/b.py: the parser", "in ./src/b.py too", "\"src/b.py\"", "src/b.py"]
    other = ["src/b.py.bak", "lib/src/b.py", "src/b.pyc", "src/b.py/more", "pkg-src/b.py", "src/b.py_old",
             "src\\b.py", "../src/b.py", "nothing here", ""]
    assert [t for t in named if not oracles.names_path(t, "src/b.py")] == []
    assert [t for t in other if oracles.names_path(t, "src/b.py")] == []
    assert not oracles.names_path("`adapters/README.md` says", "README.md")
    assert not oracles.names_path("adapters\\README.md says", "README.md")
    assert oracles.names_path("`adapters/README.md` and README.md... both", "README.md")


def test_h41_a11_a_codex_lines_tokens_are_in_the_models_figures_and_a_line_with_none_is_not_recorded(repo):
    """H-41 A11 (Amendment 2). The figures of c01's own session, as `codex exec` printed them."""
    from intellirig import story
    line = {"from": "2026-03-02T09:00:00Z", "to": "2026-03-02T17:00:00Z", "parent": None, "agent": "codex",
            "agent_version": "0.1.2", "model_source": "transcript", "calls": 11, "refusals": {}, "asks": 0,
            "gate_failures": 0, "context_peak": 26572,
            "models": {"model-c": {"calls": 12, "input": 14445, "cache_read": 288786, "cache_write": 0, "output": 857}}}
    none = {**line, "models": {"model-d": {"calls": 11}}, "model_source": "hook"}
    del none["context_peak"]
    c, d = story.model_cost([], [], [], {"a" * 40: [line], "b" * 40: [none]})
    said = dict(story.cost_figures(c))["tokens"]
    assert said.startswith("304,088 over ") and "95% of what was sent read from cache; largest context 26,572" in said
    assert "tokens" not in d and dict(story.cost_figures(d))["tokens"] == "not recorded"
    assert '"not recorded"' in story.PAGE and "not reported by the agent" not in story.PAGE
