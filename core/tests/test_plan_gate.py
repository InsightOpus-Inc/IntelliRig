# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import pytest

from intellirig import acceptance_table as at, config, plan_gate

TABLE = """| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/test_x.py` | the new cases pass | 12 passed |
| L1 | local | PASS | repo | `tool --dry-run` | 0 rows changed | 0 rows |
| M1 | manual | {m1} | staging account | Settings, Save | "Saved" banner | {ev} |
"""

PLAN = """---
name: unit-7-plan
approved:
  by: {by}
  at: {at}
  message: {message}
{extra}---
# Unit 7: plan

## Context
x
## Do-not-repeat lookup
x
## Forbidden actions
x
## A: the change
x
## Acceptance

{table}
## Post-implementation audit
x
## Release runbook: NONE
## Deferred: NONE
"""


def plan_text(by='"t <t@example.com>"', at_='"2026-03-01T10:00:00Z"', message='"yes, build it"',
              extra="", m1="PASS", ev="owner, 2026-03-02"):
    return PLAN.format(by=by, at=at_, message=message, extra=extra, table=TABLE.format(m1=m1, ev=ev))


@pytest.fixture
def project(repo):
    repo.configure(plan={"enforce": True})
    (repo / "docs" / "records" / "plans").mkdir(parents=True)
    (repo / "src").mkdir()
    (repo / "src" / "app.py").write_text("x = 1\n")

    def write_plan(text, name="unit-7-plan.md"):
        (repo / "docs" / "records" / "plans" / name).write_text(text)

    repo.write_plan = write_plan
    return repo


def decide(repo, files=("src/app.py",), env=None):
    root, cfg = config.load(repo)
    return plan_gate.decide(root, cfg, list(files), env or {})


# ----------------------------------------------------------------- what is code


@pytest.mark.parametrize("path,code", [
    ("src/app.py", True), ("Dockerfile", True), ("config/settings.yaml", True), ("tests/test_x.py", True),
    ("rig/tools/intellirig/gates.py", True), (".githooks/pre-commit", True), ("unknown.bin", True),
    ("docs/guide/setup.md", False), ("README.md", False), ("src/NOTES.md", False),
    ("rig/rules/local/x.md", False), ("rig/records/causal-graph.json", False), ("docs/img/a.png", False),
    (".gitignore", False), ("./docs/a.txt", False), (".github/workflows/ci.yml", True), ("./.env.example", True),
])
def test_everything_is_code_unless_listed(path, code):
    assert plan_gate.is_code(path, config.DEFAULTS) is code


# ------------------------------------------------------------------- the gate


def test_docs_only_changes_need_no_plan(project):
    assert decide(project, files=()) == ([], ["no code in this change"])


def test_code_without_an_open_plan_is_refused(project):
    failures, _ = decide(project)
    assert len(failures) == 1 and "there is no open plan" in failures[0] and "src/app.py is code" in failures[0]


def test_an_approved_plan_with_settled_acceptance_allows_code(project):
    project.write_plan(plan_text())
    failures, notes = decide(project)
    assert failures == [] and notes == ["plan: docs/records/plans/unit-7-plan.md, approved 2026-03-01T10:00:00Z"]


@pytest.mark.parametrize("kwargs,needle", [
    ({"message": '""'}, "`approved.message` is empty"),
    ({"by": "null"}, "`approved.by` is empty"),
    ({"at_": '"yesterday afternoon"'}, "not UTC RFC 3339 to the second"),
    ({"by": '"someone else <x@y.z>"'}, "but the repository's git identity is 't <t@example.com>'"),
    ({"extra": "  kind: verbal\n"}, "is not `approval` or `plan_deferral`"),
    ({"extra": "  kind: plan_deferral\n"}, "a plan deferral needs `approved.iou`"),
])
def test_an_incomplete_approval_record_is_refused(project, kwargs, needle):
    project.write_plan(plan_text(**kwargs))
    failures, _ = decide(project)
    assert any(needle in f for f in failures), failures


def test_a_repository_with_no_git_identity_is_named_as_such(project, monkeypatch):
    monkeypatch.delenv("RIG_CI", raising=False)
    project.write_plan(plan_text())
    project.git("config", "--unset", "user.name")
    project.git("config", "--unset", "user.email")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(project / "no-global-config"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    failures, _ = decide(project)
    assert failures == [f"docs/records/plans/unit-7-plan.md does not yet allow code: {plan_gate.NO_IDENTITY}"]


def test_judged_in_ci_the_approver_is_not_compared_with_the_machine_and_the_seal_still_is(project, monkeypatch):
    from intellirig import approve
    root, cfg = config.load(project)
    project.write_plan(plan_text(by="null", at_="null", message="null"))
    plan = project / "docs" / "records" / "plans" / "unit-7-plan.md"
    approve.record(plan, root, cfg, "yes, build it", "2026-03-01T10:00:00Z", None, None, "someone else <x@y.z>")
    assert any("but the repository's git identity is 't <t@example.com>'" in f for f in decide(project)[0])
    monkeypatch.setenv("RIG_CI", "1")
    assert decide(project)[0] == []
    plan.write_text(plan.read_text().replace("## A: the change\nx\n", "## A: the change\ny\n"))
    assert any("the plan changed after it was approved" in f for f in decide(project)[0])


def test_judged_in_ci_an_amendments_ruling_is_not_compared_with_the_machine_and_its_seal_still_is(project, monkeypatch):
    """H-33 Amendment 1."""
    from intellirig import approve
    monkeypatch.delenv("RIG_CI", raising=False)
    root, cfg = config.load(project)
    project.write_plan(plan_text(by="null", at_="null", message="null"))
    plan = project / "docs" / "records" / "plans" / "unit-7-plan.md"
    approve.record(plan, root, cfg, "yes, build it", "2026-03-01T10:00:00Z", None, None, "t <t@example.com>")
    plan.write_text(plan.read_text().replace("## Acceptance", "## Amendment 1: one more line\n\nx\n\n## Acceptance"))
    approve.record(plan, root, cfg, "amendment 1 approved", "2026-03-02T10:00:00Z", "1", None, "someone else <x@y.z>")
    assert any("Amendment 1: its ruling is by 'someone else <x@y.z>'" in f for f in decide(project)[0])
    monkeypatch.setenv("RIG_CI", "1")
    assert decide(project)[0] == []
    plan.write_text(plan.read_text().replace("## Amendment 1: one more line\n\nx\n", "## Amendment 1: one more line\n\ny\n"))
    assert any("Amendment 1 changed after" in f for f in decide(project)[0])


def test_a_plan_with_no_record_or_a_missing_section_is_refused(project):
    project.write_plan("# a plan with no frontmatter\n")
    assert "no approval record" in decide(project)[0][0]
    project.write_plan(plan_text().replace("## Forbidden actions\nx\n", ""))
    assert decide(project)[0] == ["docs/records/plans/unit-7-plan.md does not yet allow code: no `## Forbidden actions` section"]


def test_approval_to_build_is_not_approval_to_commit(project):
    project.write_plan(plan_text(m1="OPEN", ev=""))
    failures, notes = decide(project)
    assert len(failures) == 1 and "acceptance still open for M1" in failures[0]
    waived, notes = decide(project, env={"RIG_ALLOW_UNVERIFIED": "1"})
    assert waived == [] and notes[-1].startswith("WAIVED by RIG_ALLOW_UNVERIFIED=1")


def test_prose_in_the_status_cell_is_not_a_verdict(project):
    project.write_plan(plan_text(m1="OPEN (first half PASS)", ev=""))
    failures, _ = decide(project)
    assert any("status `OPEN (first half PASS)` is not exactly one of" in f for f in failures)


def test_a_plan_deferral_allows_code_and_is_marked(project):
    project.write_plan("---\napproved:\n  by: \"t <t@example.com>\"\n  at: \"2026-03-01T10:00:00Z\"\n"
                       "  message: \"hotfix now, plan after\"\n  kind: plan_deferral\n  iou: D-7-1\n---\n# owed\n")
    failures, notes = decide(project)
    assert failures == [] and notes[0].endswith("(plan deferral)")


def test_a_plan_closes_when_a_committed_entry_cites_it(project):
    project.write_plan(plan_text())
    log = project / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("- **2026-03-03** Unit 7\n  [cause:planned plan:docs/records/plans/unit-7-plan.md] shipped\n")
    assert decide(project)[0] == []                       # staged but not committed: still under the plan
    project.git("add", "-A")
    project.git("commit", "-q", "-m", "unit 7")
    assert "there is no open plan" in decide(project)[0][0]
    project.write_plan(plan_text(), name="unit-8-plan.md")
    assert decide(project)[0] == []


def test_the_gate_is_off_until_enforced_and_status_reports(project, monkeypatch, capsys):
    monkeypatch.chdir(project)
    project.git("add", "rig.config.json")                     # the harness is already installed: only the commit
    project.git("commit", "-qm", "the harness")               # that installs it is exempt from needing a plan
    project.git("add", "-A")
    assert plan_gate.main([]) == 1 and "there is no open plan" in capsys.readouterr().out
    project.write_plan(plan_text(m1="OPEN", ev=""))
    assert plan_gate.main(["--status"]) == 0
    assert "unit-7-plan.md: approved; acceptance open: M1" in capsys.readouterr().out
    project.configure(plan={"enforce": False})                # off in the working copy only: still judged as on
    assert plan_gate.main([]) == 1 and "turns plans off" in capsys.readouterr().out
    project.git("add", "-A")
    project.git("commit", "-qm", "plans off, as if a plan had allowed it")
    assert plan_gate.main([]) == 0 and "nothing is required" in capsys.readouterr().out


# ------------------------------------- a commit is judged by the config before it


def commit_all(repo, message):
    repo.git("add", "-A")
    repo.git("commit", "-qm", message)


def test_a_commit_may_turn_plans_on_by_itself(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    (repo / "src").mkdir()
    (repo / "src" / "app.py").write_text("x = 1\n")
    repo.configure(plan={"enforce": False})
    commit_all(repo, "installed with plans off")
    repo.configure(plan={"enforce": True, "sealed_from": "2026-11-30"})
    repo.git("add", "rig.config.json")                        # rig.config.json is code, and there is no plan
    assert plan_gate.main([]) == 0 and "plans are required from the next commit" in capsys.readouterr().out
    repo.git("commit", "-qm", "plans on")
    (repo / "src" / "app.py").write_text("x = 2\n")
    repo.git("add", "src/app.py")
    assert plan_gate.main([]) == 1 and "there is no open plan" in capsys.readouterr().out


def test_a_commit_that_turns_plans_off_needs_a_plan(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    repo.configure(plan={"enforce": True})
    commit_all(repo, "installed with plans on")
    repo.configure(plan={"enforce": False})
    repo.git("add", "rig.config.json")
    out = (plan_gate.main([]), capsys.readouterr().out)
    assert out[0] == 1 and "turns plans off" in out[1] and "rig.config.json is code, and there is no open plan" in out[1]
    assert "enforcement is on (the working copy turns it off with its commit)" in (
        plan_gate.main(["--status"]), capsys.readouterr().out)[1]


def test_the_commit_that_installs_the_harness_still_needs_no_plan(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)                                   # no commit yet, so no committed config
    (repo / "src").mkdir()
    (repo / "src" / "app.py").write_text("x = 1\n")
    repo.configure(plan={"enforce": True})
    repo.git("add", "-A")
    assert plan_gate.main([]) == 0 and "this commit installs the harness" in capsys.readouterr().out


# --------------------------------------------------------- the acceptance table


def test_table_problems_name_their_row():
    doc = TABLE.format(m1="PASS", ev="x") + "| M1 | manual | PASS | a | b | c | d |\n" \
        "| A9 | robot | DONE | a | b | c | d |\n| bad | auto | PASS | a | b | c | d |\n| L7 | local | PASS | a | b |\n"
    got = "\n".join(at.problems(doc, "plan.md"))
    for needle in ("plan.md: M1: duplicate id", "A9: out of order after M1", "A9: kind `robot`",
                   "A9: status `DONE` is not exactly one of", "bad: not a case id", "L7: 5 cells, the table has 7"):
        assert needle in got
    assert at.problems("no table here") == ["no acceptance table with the header "
                                            "`| id | kind | status | workspace | steps | expected | evidence |`"]


def test_set_and_add_keep_the_table_well_formed():
    doc = TABLE.format(m1="OPEN", ev="")
    doc = at.set_status(doc, "M1", "PASS", "owner, 2026-03-02: saw the banner")
    assert "| M1 | manual | PASS | staging account | Settings, Save | \"Saved\" banner | owner, 2026-03-02: saw the banner |" in doc
    doc = at.add_row(doc, "L2", "local", "repo", "tool --apply", "3 rows")
    ids = [r["id"] for r in at.rows(doc)]
    assert ids == ["A1", "L1", "L2", "M1"] and at.problems(doc) == []
    assert at.unsettled(doc, ["local", "manual"]) == ["L2"]
    for call, needle in [(lambda: at.set_status(doc, "M1", "DONE"), "status must be one of"),
                         (lambda: at.set_status(doc, "M1", "PASS", "a | b"), "may not contain"),
                         (lambda: at.set_status(doc, "Z9", "PASS"), "no row Z9"),
                         (lambda: at.add_row(doc, "M1", "manual", "", "", ""), "already exists"),
                         (lambda: at.add_row(doc, "M2", "magic", "", "", ""), "kind must be one of")]:
        with pytest.raises(ValueError, match=needle):
            call()


def test_the_table_cli(tmp_path, capsys):
    p = tmp_path / "plan.md"
    p.write_text("# plan\n\n" + TABLE.format(m1="OPEN", ev=""))
    assert at.main([str(p), "--check"]) == 0
    assert at.main([str(p), "--set", "M1", "PASS", "--evidence", "seen"]) == 0
    assert at.main([str(p), "--set", "M1", "MAYBE"]) == 2 and "refused" in capsys.readouterr().out
    assert "| M1 | manual | PASS |" in p.read_text()


def test_the_shipped_template_satisfies_the_default_gate():
    from pathlib import Path
    text = (Path(__file__).resolve().parents[2] / "seeds" / "templates" / "plan.md").read_text(encoding="utf-8")
    assert plan_gate.section_problems(text, config.DEFAULTS["plan"]["required_sections"]) == []
    assert at.problems(text) == []
    assert "`approved.by` is empty" in plan_gate.record_problems(plan_gate.approval_record(text))


def test_editing_is_allowed_before_acceptance_but_committing_is_not(project):
    project.write_plan(plan_text(m1="OPEN", ev=""))
    root, cfg = config.load(project)
    failures, notes, plan, rec = plan_gate.approval(root, cfg, ["src/app.py"])
    assert failures == [] and plan.name == "unit-7-plan.md" and rec["message"] == "yes, build it"
    assert plan_gate.decide(root, cfg, ["src/app.py"], {})[0] != []


# ------------------------------------------------------- the pickup duty (IOUs)

LOG = """# Change log

- **2026-02-01** Earlier work
  **Trigger:** [cause:planned files:src/app.py] shipped
  **Deferred:** [D-1-1 blocked_by:owner cat:fix_tested files:src/app.py] tidy the parser;
  [D-1-2 blocked_by:owner cat:close files:src/app.py] remove the old flag;
  [D-1-3 blocked_by:owner cat:fix_tested files:src/other.py] elsewhere;
  [D-1-4 blocked_by:owner cat:decision files:src/app.py] a ruling, which no work may simply take
"""


RULING_ROW = "| D-1-4 | decision | leave (owner) | a ruling, which is not this unit's |\n"


def with_debt(project, taken="## Deferrals taken: NONE\n", path=None, log=LOG, ruling_row=True):
    """Every open deferral on the path has a row (H-18, decision 5): the ruling D-1-4 is left by the owner."""
    row = RULING_ROW if ruling_row else ""
    if path is None:
        path = "## Deferrals on the path\n| id | cat | take / leave | reason |\n|---|---|---|---|\n" + row
    elif "D-1-4" not in path:
        path += row
    (project / "docs" / "history").mkdir(parents=True, exist_ok=True)
    (project / "docs" / "history" / "change-log.md").write_text(log)
    (project / "src" / "other.py").write_text("y = 1\n")
    project.write_plan(plan_text().replace("## Context", taken + path + "## Context"))


def only(failures, needle):
    """The one failure holding `needle`; every other one is a path-row failure (H-20, decision 21: the gate now
    reports each duty a plan misses, not only the first)."""
    (hit,) = [f for f in failures if needle in f]
    assert all("has no row for" in f for f in failures if f is not hit), failures
    return hit


def test_a_plan_owes_the_eligible_deferrals_on_the_files_it_changes(project):
    with_debt(project)
    failures, _ = decide(project)
    only(failures, "carry 2 open deferral(s) it could settle, and the plan owes 2")
    assert failures[0].endswith("D-1-1, D-1-2")                    # not the one on another file, not the ruling
    assert decide(project, files=("src/other.py",))[0][0].endswith("D-1-3")
    assert decide(project, files=("src/new.py",))[0] == []         # a file no deferral names owes nothing


def test_a_unit_owes_nothing_on_the_deferrals_its_own_commit_declares(project):
    log = project / "docs" / "history" / "change-log.md"
    with_debt(project, log=LOG.split("  **Deferred:**")[0]
              + "  **Deferred:** [D-1-1 blocked_by:owner cat:fix_tested files:src/app.py] tidy the parser\n")
    project.git("add", "-A")
    project.git("commit", "-qm", "earlier")
    log.write_text(log.read_text() + "  [D-7-1 blocked_by:owner cat:harness files:src/app.py] this unit's own\n")
    project.git("add", str(log))
    failures, _ = decide(project)
    assert only(failures, "the plan owes 1").endswith("D-1-1")
    log.write_text(log.read_text().replace("[D-1-1 ", "[X-1-1 "))   # only the unit's own is open
    project.git("add", str(log))
    assert decide(project)[0] == []


def test_a_deferral_is_taken_by_the_plan_or_left_by_the_owner_never_by_the_agent(project):
    with_debt(project, taken="## Deferrals taken: 1 (1 agent)\n| id | cat |\n|---|---|\n| D-1-1 | fix_tested |\n",
              path="## Deferrals on the path\n| id | cat | take / leave | reason |\n|---|---|---|---|\n"
                   "| D-1-2 | close | leave | not now |\n")
    assert "It takes 1 and the owner left 0" in decide(project)[0][0]             # the agent's own "leave" does not count
    with_debt(project, taken="## Deferrals taken: 1 (1 agent)\n| D-1-1 | fix_tested |\n",
              path="## Deferrals on the path\n| D-1-2 | close | leave (owner) | the flag is still read in production |\n")
    failures, notes = decide(project)
    assert failures == [] and "pickup: owed 2, took 1, left by the owner 1" in notes
    root, cfg = config.load(project)
    assert plan_gate.pickup("## Deferrals taken\nD-9-9\n", ["D-1-1"], cfg)["met"] is False   # naming an unrelated one


def test_the_duty_is_capped_and_a_plan_deferral_owes_nothing(project):
    many = "".join(f"  [D-2-{i} blocked_by:owner cat:close files:src/app.py] item {i};\n" for i in range(1, 6))
    with_debt(project, log=LOG.replace("  **Deferred:** ", "  **Deferred:** " + many.strip() + "\n  "),
              taken="## Deferrals taken: 3\nD-2-1, D-2-2, D-2-3\n",
              path="## Deferrals on the path\n" + "".join(f"| {i} | close | propose (owner) | a unit of its own |\n"
                                                         for i in ("D-2-4", "D-2-5", "D-1-1", "D-1-2")))
    failures, notes = decide(project)
    assert failures == [] and "pickup: owed 3, took 3" in notes[-1]               # seven are open; three are owed
    project.write_plan(plan_text(extra="  kind: plan_deferral\n  iou: D-1-1\n"))
    assert decide(project)[0] == []


def test_what_a_plan_took_must_be_resolved_by_the_entry_that_closes_it(project):
    with_debt(project, taken="## Deferrals taken: 2\nD-1-1, D-1-2\n")
    closing = ("- **2026-03-05** Unit 7\n  **Trigger:** [cause:planned resolves:D-1-1 "
               "plan:docs/records/plans/unit-7-plan.md files:src/app.py] done\n\n")
    log = project / "docs" / "history" / "change-log.md"
    log.write_text(LOG.replace("# Change log\n\n", "# Change log\n\n" + closing))
    project.git("add", "-A")
    failures, _ = decide(project)
    assert failures and "took D-1-2, and the change-log entry that closes the plan does not resolve it" in failures[0]
    log.write_text(log.read_text().replace("resolves:D-1-1 ", "resolves:D-1-1,D-1-2 "))
    (project / "tests").mkdir()
    (project / "tests" / "test_app.py").write_text("def test_parser():\n    pass\n")   # D-1-1's evidence
    project.git("add", "-A")
    assert decide(project)[0] == []


def test_a_deferral_mentioned_in_a_sentence_is_not_taken(project):
    """Seen drafting H-7: a sentence saying D-H-4-19 would be left met the duty, as if it were taken."""
    said = "## Deferrals taken: 0\n\nD-1-1 is on these files; the owner will leave it, and D-1-2 too.\n"
    with_debt(project, taken=said)
    failure = only(decide(project)[0], "It takes 0 and the owner left 0")
    assert "It takes 0 and the owner left 0" in failure and failure.endswith("D-1-1, D-1-2")
    root, cfg = config.load(project)
    assert plan_gate.taken_ids(said) == set()
    log = project / "docs" / "history" / "change-log.md"                          # nor must the closing entry resolve it
    log.write_text(LOG.replace("# Change log\n\n", "# Change log\n\n- **2026-03-05** Unit 7\n  **Trigger:** [cause:planned "
                               "plan:docs/records/plans/unit-7-plan.md files:src/app.py] done\n\n"))
    project.git("add", "-A")
    assert not any("does not resolve it" in f for f in decide(project, files=("src/new.py",))[0])
    assert "took D-1-1" not in " ".join(decide(project)[0])


@pytest.mark.parametrize("taken", [
    "| id | cat |\n|---|---|\n| D-1-1 | fix_tested |\n| D-1-2 | close |\n",      # the template's table
    "- D-1-1: tidy the parser\n- [D-1-2] remove the old flag\n",                 # list items
    "D-1-1, D-1-2\n",                                                             # a line of ids
])
def test_a_deferral_is_taken_by_a_row_a_list_item_or_a_line_of_ids(project, taken):
    with_debt(project, taken="## Deferrals taken: 2\n" + taken + "> D-1-4 in a quoted note is not taken\n")
    assert plan_gate.taken_ids("## Deferrals taken: 2\n" + taken) == {"D-1-1", "D-1-2"}
    failures, notes = decide(project)
    assert failures == [] and "pickup: owed 2, took 2, left by the owner 0" in notes


def test_a_finished_unit_is_closed_before_the_next_is_committed(project):
    """Seen live: phase 2 was committed while phase 1 sat approved, accepted and uncited, and neither was scored."""
    import os
    plans = project / "docs/records/plans"
    project.write_plan(plan_text(m1="PASS"), name="unit-6-plan.md")                    # finished, never closed
    project.write_plan(plan_text(m1="PASS"), name="unit-7-plan.md")                    # the work being committed
    os.utime(plans / "unit-6-plan.md", (1_000_000_000, 1_000_000_000))                 # older
    failures, _ = decide(project)
    assert len(failures) == 1 and "docs/records/plans/unit-6-plan.md is finished and not closed" in failures[0]
    assert "plan:docs/records/plans/unit-6-plan.md" in failures[0]
    # Closing it is one log entry, in either log, committed.
    log = project / "docs/history/harness-log.md"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("# Harness log\n\n- **2026-03-03** Unit 6\n  **Trigger:** [cause:planned plan:docs/records/plans/unit-6-plan.md] done\n")
    project.git("add", "-A")
    assert decide(project)[0] == []                                                    # staged with this commit is enough
    project.git("commit", "-qm", "close unit 6")
    assert decide(project)[0] == []
    # A unit still being verified does not block another.
    project.write_plan(plan_text(m1="OPEN", ev=""), name="unit-5-plan.md")
    os.utime(plans / "unit-5-plan.md", (1_000_000_000, 1_000_000_000))
    assert decide(project)[0] == []


def test_a_change_is_judged_against_the_plan_its_subject_names(project, monkeypatch, capsys):
    """H-17, A8 (D-H-4-12): two open plans; the older is approved, the newer is not."""
    import os
    plans = project / "docs/records/plans"
    project.write_plan(plan_text(), name="H-6-plan.md")
    project.write_plan(PLAN.format(by="null", at="null", message="null", extra="",
                                   table=TABLE.format(m1="OPEN", ev="")), name="H-7-plan.md")
    os.utime(plans / "H-6-plan.md", (1_000_000_000, 1_000_000_000))                    # older
    root, cfg = config.load(project)
    failures, notes = plan_gate.decide(root, cfg, ["src/app.py"], {}, subject="H-6: fix the parser")
    assert failures == [] and "chosen: the plan of H-6, which the commit's subject names" in notes
    failures, _ = plan_gate.decide(root, cfg, ["src/app.py"], {}, subject="Fix the parser")
    assert failures and all("H-7-plan.md does not yet allow code" in f for f in failures)
    assert "the subject names no unit; the newest of 2 open plans was used" in failures[0]
    failures, _ = plan_gate.decide(root, cfg, ["src/app.py"], {}, subject="H-9: fix the parser")
    assert "the subject names H-9, which has no open plan; the newest of 2 open plans was used" in failures[0]
    # As the hooks run it: pre-commit cannot read the subject and leaves the choice to the commit-msg gate.
    monkeypatch.chdir(project)
    project.git("add", "rig.config.json")
    project.git("commit", "-qm", "the harness")
    project.git("add", "-A")
    assert plan_gate.main([]) == 0 and "the commit-msg gate judges this change" in capsys.readouterr().out
    assert plan_gate.main(["--subject", "H-6: fix the parser"]) == 0
    assert plan_gate.main(["--subject", "Fix the parser"]) == 1 and "the newest of 2" in capsys.readouterr().out


def test_with_one_open_plan_the_commit_msg_gate_leaves_it_to_pre_commit(project, monkeypatch, capsys):
    project.write_plan(plan_text(), name="H-6-plan.md")
    monkeypatch.chdir(project)
    project.git("add", "rig.config.json")
    project.git("commit", "-qm", "the harness")
    project.git("add", "-A")
    assert plan_gate.main([]) == 0
    capsys.readouterr()
    assert plan_gate.main(["--subject", "Fix the parser"]) == 0 and capsys.readouterr().out == ""


# ------------------------------------------------- Article 19: a release is a tested commit (H-13 Amendment 9, A19)

def with_row(kind, status, rid="A2"):
    return plan_text(extra="").replace(
        "| L1 | local |", f"| {rid} | {kind} | {status} | n/a | `x` | y | |\n| L1 | local |")


RELEASE = {"RIG_FULL": "1"}


@pytest.mark.parametrize("kind,status", [("auto", "OPEN"), ("local", "OPEN"), ("probe", "OPEN"), ("auto", "FAIL")])
def test_a_release_with_any_open_row_is_refused_whatever_its_kind(project, kind, status):
    project.write_plan(with_row(kind, status))
    failures, _ = decide(project, env=RELEASE)
    assert len(failures) == 1, failures
    assert f"this is a release, and acceptance is still open for A2 ({kind}, {status})" in failures[0]
    assert "Article 19" in failures[0] and "auto-post-release, manual-post-release, prod" in failures[0]


@pytest.mark.parametrize("kind", ["auto-post-release", "manual-post-release", "prod"])
def test_a_release_lets_through_only_rows_that_can_be_checked_after_the_commit_leaves(project, kind):
    project.write_plan(with_row(kind, "OPEN"))
    failures, _ = decide(project, env=RELEASE)
    assert failures == []


def test_a_commit_that_is_not_a_release_is_judged_by_the_blocking_kinds_as_before(project):
    project.write_plan(with_row("auto", "OPEN"))
    failures, _ = decide(project)
    assert failures == []


def test_a_release_is_detected_by_the_staged_change_log_as_rig_gates_detects_it(project):
    import subprocess
    project.write_plan(with_row("auto", "OPEN"))
    root, cfg = config.load(project)
    log = root / cfg["release"]["trigger_paths"][0]
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("# Change log\n")
    subprocess.run(["git", "add", str(log)], cwd=root, check=True)
    assert plan_gate.is_release(root, cfg, {})
    failures, _ = decide(project)
    assert len(failures) == 1 and "this is a release" in failures[0]


def test_the_new_kind_is_a_kind_of_the_table():
    assert "auto-post-release" in at.KINDS
    doc = TABLE.format(m1="PASS", ev="x").replace("| A1 | auto | PASS |", "| A1 | auto-post-release | OPEN |")
    assert at.unsettled_except(doc, ("auto-post-release",)) == []
    assert at.unsettled_except(doc, ()) == [("A1", "auto-post-release", "OPEN")]


# --------------------------------------- H-18: every deferral on the path has a row, and settles on evidence


def test_an_open_deferral_on_the_path_with_no_row_is_refused_whatever_its_category(project):
    """A7: D-1-4 is a ruling, never eligible for pickup, and still the plan says what becomes of it."""
    with_debt(project, taken="## Deferrals taken: 2\nD-1-1, D-1-2\n", ruling_row=False)
    (failure,) = decide(project)[0]
    assert "open deferrals the plan has no row for: D-1-4" in failure
    with_debt(project, taken="## Deferrals taken: 2\nD-1-1, D-1-2\n")
    assert decide(project)[0] == []


def test_every_failure_of_a_plan_is_reported_in_one_run(project):
    """H-20 A56 (decision 21): open acceptance rows no longer hide a deferral on the path with no row."""
    with_debt(project, taken="## Deferrals taken: 2\nD-1-1, D-1-2\n", ruling_row=False)
    project.write_plan(with_row("auto", "OPEN").replace(
        "## Context", "## Deferrals taken: 2\nD-1-1, D-1-2\n## Deferrals on the path\n"
        "| id | cat | take / leave | reason |\n|---|---|---|---|\n## Context"))
    failures, _ = decide(project, env=RELEASE)
    assert len(failures) == 2, failures
    assert "this is a release, and acceptance is still open for A2" in failures[0]
    assert "open deferrals the plan has no row for: D-1-4" in failures[1]


def test_the_entry_that_closes_the_plan_resolves_only_what_the_plan_took(project):
    """A9."""
    with_debt(project, taken="## Deferrals taken: 2\nD-1-1, D-1-2\n")
    closing = ("- **2026-03-05** Unit 7\n  **Trigger:** [cause:planned resolves:D-1-1,D-1-2,D-1-3 "
               "plan:docs/records/plans/unit-7-plan.md files:src/app.py] done\n\n")
    log = project / "docs" / "history" / "change-log.md"
    log.write_text(LOG.replace("# Change log\n\n", "# Change log\n\n" + closing))
    project.git("add", "-A")
    # The gate also reports that D-1-1, a fix_tested deferral, is resolved with no test changed (decision 21).
    (failure,) = [f for f in decide(project)[0] if "which the plan does not take" in f]
    assert "resolves D-1-3, which the plan does not take" in failure


EVIDENCE_LOG = """# Change log

- **2026-02-01** Earlier work
  **Trigger:** [cause:planned files:src/app.py] shipped
  **Deferred:** [D-5-1 blocked_by:owner cat:fix_tested files:src/app.py] a test;
  [D-5-2 blocked_by:owner cat:harness files:src/hooks.py] a hook;
  [D-5-3 blocked_by:owner cat:fix_visual files:src/app.py] a screen;
  [D-5-4 blocked_by:owner cat:dependency files:src/app.py] a library
"""


def _release_resolving(project, ids, m1="PASS", work=None):
    """A unit that took `ids`: the last release, then the unit's work (`work`) committed after it, then its own
    release, which stages the entry and src/app.py."""
    taken = "## Deferrals taken\n" + ", ".join(ids) + "\n"
    path = "## Deferrals on the path\n" + "".join(f"| {i} | x | leave (owner) | not this unit |\n"
                                                  for i in ("D-5-1", "D-5-2", "D-5-3", "D-5-4") if i not in ids)
    with_debt(project, taken=taken, path=path, log=EVIDENCE_LOG, ruling_row=False)
    project.write_plan((project / "docs/records/plans/unit-7-plan.md").read_text().replace(
        "| M1 | manual | PASS |", f"| M1 | manual | {m1} |"))
    project.git("add", "-A")
    project.git("commit", "-qm", "the last release")
    if work:
        work()
        project.git("add", "-A")
        project.git("commit", "-qm", "unit 7: the work")
    closing = (f"- **2026-03-05** Unit 7\n  **Trigger:** [cause:planned resolves:{','.join(ids)} "
               "plan:docs/records/plans/unit-7-plan.md files:src/app.py] done\n\n")
    log = project / "docs" / "history" / "change-log.md"
    log.write_text(EVIDENCE_LOG.replace("# Change log\n\n", "# Change log\n\n" + closing))
    (project / "src" / "app.py").write_text("x = 2\n")
    project.git("add", "-A")
    return decide(project)[0]


@pytest.mark.parametrize("did,sought", [
    ("D-5-1", "a changed test file"),
    ("D-5-2", "a change to a file it names (src/hooks.py) or to a harness file"),
    ("D-5-3", "a `manual` acceptance row of the plan reading PASS"),
    ("D-5-4", "a changed dependency manifest or lockfile"),
])
def test_a_deferral_resolved_without_its_evidence_is_refused(project, did, sought):
    """A5. The unit's work is committed; the release itself changes only the log and src/app.py."""
    (failure,) = _release_resolving(project, [did], m1="WAIVED" if did == "D-5-3" else "PASS")
    assert f"{did} (cat:" in failure and "is closed without evidence" in failure and sought in failure


def test_a_fix_tested_deferral_with_a_changed_test_passes(project):
    """A5. The unit changed a test in a commit after the last log entry: that is the unit's work."""
    def work():
        (project / "tests").mkdir()
        (project / "tests" / "test_app.py").write_text("def test_it():\n    pass\n")
    assert _release_resolving(project, ["D-5-1"], work=work) == []


def test_a_ruled_check_rides_along_with_the_unit_that_strikes_its_rule(project):
    """A6: the rule's planned deferral names another file, and the entry strikes the rule."""
    (project / "rig" / "rules" / "keeps-striking.md").write_text(
        "---\nname: keeps-striking\ndescription: \"d\"\ntransfer: practice\norigin: induced\n"
        "enforcement: {kind: prose, ref: \"a check is planned\", planned: D-6-1}\noccurrences: []\n---\nbody\n")
    log_text = ("# Change log\n\n- **2026-02-01** Earlier work\n  **Trigger:** [cause:planned files:src/app.py] shipped\n"
                "  **Deferred:** [D-6-1 blocked_by:owner cat:harness files:src/elsewhere.py] build the check\n")
    with_debt(project, log=log_text, ruling_row=False)
    (project / "src" / "elsewhere.py").write_text("z = 1\n")
    project.git("add", "-A")
    project.git("commit", "-qm", "base")
    log = project / "docs" / "history" / "change-log.md"
    log.write_text(log_text.replace("# Change log\n\n", "# Change log\n\n- **2026-03-05** A strike\n  **Trigger:** "
                                    "[cause:incident pattern:keeps-striking files:src/new.py] it happened again\n\n"))
    project.git("add", "-A")
    (failure,) = decide(project, files=("src/new.py",))[0]
    assert "no row for: D-6-1" in failure and "D-6-1 rides along with rule keeps-striking" in failure
    with_debt(project, log=log.read_text(), ruling_row=False,
              path="## Deferrals on the path\n| D-6-1 | harness | leave (owner) | its own unit |\n")
    assert decide(project, files=("src/new.py",))[0] == []
