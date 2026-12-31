# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""An approval is sealed to the text approved; what is added later is an amendment with a ruling of its own."""
import pytest

from intellirig import approve, bench, config, plan_gate
from test_plan_gate import decide, plan_text, project  # noqa: F401

WHO = "t <t@example.com>"
REL = "docs/records/plans/unit-7-plan.md"
UNAPPROVED = dict(by="null", at_="null", message="null")


@pytest.fixture
def plan(project):  # noqa: F811
    project.write_plan(plan_text(**UNAPPROVED))
    root, cfg = config.load(project)
    path = project / REL

    def rule(message="yes, build it", **kw):
        return approve.record(path, root, cfg, message, identity=WHO, at="2026-03-01T10:00:00Z", **kw)

    def edit(old, new):
        path.write_text(path.read_text().replace(old, new))
    project.rule, project.edit, project.path = rule, edit, path
    return project


def test_approving_writes_the_record_with_a_fingerprint_and_the_gate_passes(plan):
    assert plan.rule().startswith("approved, sealed to ")
    rec = plan_gate.approval_record(plan.path.read_text())
    assert (rec["by"], rec["at"], rec["message"]) == (WHO, "2026-03-01T10:00:00Z", "yes, build it")
    assert len(rec["fingerprint"]) == 32 and decide(plan)[0] == []


def test_a_requirement_added_after_approval_is_refused_until_it_is_an_amendment(plan):
    plan.rule()
    plan.edit("## A: the change\nx\n", "## A: the change\nx\nAlso export to CSV.\n")
    (found,) = decide(plan)[0]
    assert "the plan changed after it was approved" in found and "## Amendment N: <title>" in found
    plan.edit("Also export to CSV.\n", "")
    assert decide(plan)[0] == []


def test_sections_filled_in_as_the_work_goes_are_outside_the_seal(plan):
    plan.rule()
    plan.edit("## Post-implementation audit\nx\n", "## Post-implementation audit\nRead every changed file; one fix.\n")
    plan.edit("owner, 2026-03-02", "owner, 2026-03-09")                     # an acceptance row's evidence
    plan.edit("## Deferred: NONE\n", "## Deferred: NONE\n\n## Appendix: decision history\nfirst tried y\n")
    assert decide(plan)[0] == []


def test_blank_lines_and_line_endings_are_not_a_change(plan):
    plan.rule()
    plan.path.write_bytes(plan.path.read_text().replace("## Context\nx\n", "## Context\n\nx  \n").replace("\n", "\r\n").encode())
    assert decide(plan)[0] == []


def test_an_amendment_blocks_until_the_owner_rules_then_allows(plan):
    plan.rule()
    plan.edit("## Acceptance", "## Amendment 1: export to CSV\nThe report also downloads as CSV.\n\n## Acceptance")
    (found,) = decide(plan)[0]
    assert "Amendment 1 has no ruling" in found and "nothing is committed under this plan until then" in found
    assert plan.rule("ok add the csv export", amendment="1").startswith("Amendment 1 approved")
    assert decide(plan)[0] == []
    plan.edit("also downloads as CSV.", "also downloads as CSV and XLSX.")
    assert "Amendment 1 changed after the owner ruled on it" in decide(plan)[0][0]


def test_an_amendment_can_be_deferred_to_a_later_unit(plan):
    plan.rule()
    plan.edit("## Acceptance", "## Amendment 1a: dark mode\nA dark theme.\n\n## Acceptance")
    with pytest.raises(ValueError, match="D-<slug>-<n>"):
        plan.rule("next phase", amendment="1a", defer="later")
    assert "deferred under D-unit-7-1" in plan.rule("next phase", amendment="1a", defer="D-unit-7-1")
    assert decide(plan)[0] == []
    front, _ = approve.split(plan.path.read_text())
    assert front["amendments"]["1a"]["kind"] == "deferred" and front["amendments"]["1a"]["iou"] == "D-unit-7-1"


def test_what_cannot_be_recorded(plan):
    with pytest.raises(ValueError, match="not approved yet"):
        plan.rule(amendment="1")
    with pytest.raises(ValueError, match="cannot be empty"):
        plan.rule(" ")
    plan.rule()
    with pytest.raises(ValueError, match="already approved and sealed"):
        plan.rule("again")
    with pytest.raises(ValueError, match="no `## Amendment 2: <title>` section"):
        plan.rule(amendment="2")
    plan.edit("## Acceptance", "## Amendment 2: x\ny\n\n## Acceptance")
    plan.rule(amendment="2")
    with pytest.raises(ValueError, match="already has a ruling"):
        plan.rule(amendment="2")


def test_a_committed_approval_cannot_be_changed_and_sealed_again(plan):
    plan.rule()
    plan.git("add", "-A")
    plan.git("commit", "-qm", "plan")
    plan.edit("## A: the change\nx\n", "## A: the change\nx and much more\n")
    root, cfg = config.load(plan)
    front, body = approve.split(plan.path.read_text())
    front["approved"]["fingerprint"] = approve.fingerprints(plan.path.read_text(), cfg)[0]      # sealed again by hand
    approve._write(plan.path, front, body)
    (found,) = decide(plan)[0]
    assert "differs from the one first committed" in found
    with pytest.raises(ValueError, match="already approved and sealed"):
        front["approved"].pop("fingerprint")
        approve._write(plan.path, front, body)
        plan.rule("again")


def test_a_ruling_with_no_section_and_a_ruling_by_someone_else_are_refused(plan):
    plan.rule()
    plan.edit("## Acceptance", "## Amendment 1: x\ny\n\n## Acceptance")
    root, cfg = config.load(plan)
    approve.record(plan.path, root, cfg, "ok", identity="someone <else@example.com>", amendment="1")
    assert "its ruling is by 'someone <else@example.com>'" in decide(plan)[0][0]
    plan.edit("## Amendment 1: x\ny\n\n", "")
    assert "the plan has no such section" in decide(plan)[0][0]


def test_an_unsealed_approval_is_legacy_until_the_project_adopts_sealing(project):  # noqa: F811
    project.write_plan(plan_text())
    assert decide(project)[0] == []
    project.configure(plan={"enforce": True, "sealed_from": "2026-01-01"})
    assert "the approval is not sealed" in decide(project)[0][0]
    project.configure(plan={"enforce": True, "sealed_from": "2026-06-01"})          # approved before adoption
    assert decide(project)[0] == []


def test_show_says_what_is_sealed_free_and_unruled(plan):
    plan.rule()
    plan.edit("## Acceptance", "## Amendment 1: x\ny\n\n## Acceptance")
    root, cfg = config.load(plan)
    out = approve.show(plan.path.read_text(), root, REL, cfg, WHO)
    assert "approved 2026-03-01T10:00:00Z by t <t@example.com>, sealed" in out
    assert "sealed by the approval" in out and "free: filled in as the work goes" in out and "NO RULING" in out


def test_h40_a4_show_exits_1_when_it_prints_a_problem_and_0_otherwise(project, monkeypatch, capsys):  # noqa: F811
    """H-40 A4, through `main` as `rig approve <plan> --show` runs it. Up to 0.25.6 it printed the PROBLEM line and
    exited 0: an outside report's case, a plan whose approval block was written by hand. The code is taken from
    the problems found, never from the printed text, so a plan that only holds the word exits 0."""
    monkeypatch.chdir(project)
    project.configure(plan={"enforce": True, "sealed_from": "2026-01-01"})
    root, cfg = config.load(project)

    def show():
        capsys.readouterr()
        code = approve.main([REL, "--show"])
        return code, capsys.readouterr().out

    project.write_plan(plan_text(**UNAPPROVED))
    code, out = show()
    assert code == 0 and "not approved" in out and "PROBLEM" not in out
    approve.record(project / REL, root, cfg, "yes, build it", identity=WHO, at="2026-03-01T10:00:00Z")
    code, out = show()
    assert code == 0 and ", sealed" in out and "PROBLEM" not in out

    project.write_plan(plan_text())                                         # the approval block written by hand
    code, out = show()
    assert code == 1 and "NOT sealed" in out and "  PROBLEM: the approval is not sealed" in out

    project.write_plan(plan_text(**UNAPPROVED).replace("## Acceptance", "## PROBLEM: the word in a heading\n\ntext\n\n"
                                                       "## Acceptance"))
    approve.record(project / REL, root, cfg, "yes, build it", identity=WHO, at="2026-03-01T10:00:00Z")
    code, out = show()
    assert code == 0 and "## PROBLEM: the word in a heading" in out and "  PROBLEM: " not in out

    (project / REL).write_text((project / REL).read_text().replace("\ntext\n", "\ntext, changed after the approval\n"))
    code, out = show()
    assert code == 1 and "  PROBLEM: the plan changed after it was approved" in out


def test_an_amendment_ruling_is_attributed_on_the_bench(plan):
    plan.rule()
    plan.edit("## Acceptance", "## Amendment 1: x\ny\n\n## Acceptance")
    plan.rule("ok", amendment="1")
    root, cfg = config.load(plan)
    plan.edit("## Acceptance", "## Amendment 2: z\ny\n\n## Acceptance")
    plan.rule("later", amendment="2", defer="D-unit-7-1")
    got = bench.rulings(root, cfg)[0]
    refs = {r["ref"]: r["kind"] for r in got}
    assert refs[REL] == "approved" and refs[REL + "#amendment-1"] == "approved" and refs[REL + "#amendment-2"] == "deferred"
    assert bench.render(bench.report(root, cfg))                                  # the report takes them as it finds them


def test_an_amendment_may_not_carry_its_own_acceptance_table(plan):
    """Found on the first live run: the rows would be sealed with the ruling, and shadow the plan's table."""
    from intellirig import acceptance_table as at
    from test_plan_gate import TABLE
    plan.rule()
    mine = TABLE.format(m1="OPEN", ev="").replace("| M1 |", "| M9 |")
    plan.edit("## Acceptance", "## Amendment 1: x\ny\n\n" + mine + "\n## Acceptance")
    assert at.unsettled(plan.path.read_text(), ["manual"]) == []            # the gate still reads the plan's own table
    found = decide(plan)[0]
    assert any("Amendment 1 has an acceptance table of its own" in f for f in found)
    with pytest.raises(ValueError, match="acceptance table of its own"):
        plan.rule("ok", amendment="1")


# ------------------------------------------- what the owner left is recorded by a ruling

PATH = ("## Deferrals taken: NONE\n\n## Deferrals on the path\n| id | cat | take / leave | reason |\n|---|---|---|---|\n"
        "| D-1-1 | fix_tested | leave (owner) | not now |\n"
        "| D-1-4 | decision | leave (owner) | a ruling, which is not this unit's |\n")


@pytest.fixture
def owed(plan):
    """A plan on src/app.py, which carries D-1-1 and D-1-2 (both owed); the plan marks D-1-1 left."""
    from test_plan_gate import LOG
    (plan / "docs" / "history").mkdir(parents=True, exist_ok=True)
    (plan / "docs" / "history" / "change-log.md").write_text(LOG)
    plan.edit("## Context", PATH + "\n## Context")
    return plan


def test_an_approval_records_what_the_plan_left_at_that_moment(owed):
    owed.rule()
    assert plan_gate.approval_record(owed.path.read_text())["left"] == ["D-1-1", "D-1-4"]
    owed.edit("## Acceptance", "## Amendment 1: x\ny\n\n## Acceptance")
    owed.edit("| D-1-1 | fix_tested | leave (owner) | not now |\n",
              "| D-1-1 | fix_tested | leave (owner) | not now |\n| D-1-2 | close | leave (owner) | later |\n")
    owed.rule("ok", amendment="1")
    front, _ = approve.split(owed.path.read_text())
    assert front["amendments"]["1"]["left"] == ["D-1-1", "D-1-2", "D-1-4"]
    root, cfg = config.load(owed)
    assert "left: D-1-1" in approve.show(owed.path.read_text(), root, REL, cfg, WHO)


def test_a_leave_row_added_after_approval_is_not_the_owners_ruling(owed):
    owed.rule()
    owed.edit("| D-1-1 | fix_tested | leave (owner) | not now |\n",
              "| D-1-1 | fix_tested | leave (owner) | not now |\n| D-1-2 | close | leave (owner) | later |\n")
    failures = decide(owed)[0]
    (found,) = [f for f in failures if "the owner left 1" in f]
    # H-20 decision 21: the gate also reports that D-1-2 has no row the owner's ruling records.
    assert all(f is found or "has no row for: D-1-2" in f for f in failures), failures
    assert "the owner left 1" in found and found.endswith("D-1-2")
    assert "D-1-2 is marked leave (owner), but no approval of the plan records it" in found
    owed.edit("## Acceptance", "## Amendment 1: leave D-1-2\nThe owner leaves the old flag.\n\n## Acceptance")
    owed.rule("leave it", amendment="1")                                          # the owner rules with the row there
    assert decide(owed)[0] == []


def test_other_rows_of_the_path_may_change_and_an_old_approval_reads_its_rows(owed):
    owed.edit("| D-1-1 | fix_tested | leave (owner) | not now |\n",
              "| D-1-1 | fix_tested | leave (owner) | not now |\n| D-1-2 | close | leave (owner) | later |\n")
    owed.rule()
    owed.edit("| later |", "| later: the flag is read in production |")                 # a reason filled in
    owed.edit("| D-1-2 | close | leave (owner) | later: the flag is read in production |\n",
              "| D-1-2 | close | leave (owner) | later: the flag is read in production |\n| D-1-3 | fix_tested | take | x |\n")
    assert decide(owed)[0] == []
    owed.path.write_text(owed.path.read_text().replace("  left:\n  - D-1-1\n  - D-1-2\n  - D-1-4\n", ""))   # recorded before H-7
    assert "left" not in plan_gate.approval_record(owed.path.read_text())
    owed.edit("| D-1-1 | fix_tested | leave (owner) | not now |\n", "| D-1-1 | fix_tested | leave (owner) | not now |\n")
    assert plan_gate.pickup(owed.path.read_text(), ["D-1-1", "D-1-2"], config.load(owed)[1])["met"] is True


# ------------------------------------- an acceptance row is a requirement, held to the latest ruling

from intellirig import acceptance_table as at                                               # noqa: E402

AMEND = "## Amendment 1: one more check\nRow A2 checks the export.\n\n## Acceptance"


def acceptance_failures(repo):
    return [f for f in decide(repo)[0] if "acceptance row" in f]


def test_each_ruling_records_the_rows_it_approved(plan):
    plan.rule()
    rec = plan_gate.approval_record(plan.path.read_text())["acceptance"]
    assert sorted(rec) == ["A1", "L1", "M1"] and all(isinstance(v, str) and v for v in rec.values())
    plan.path.write_text(at.add_row(plan.path.read_text(), "A2", "auto", "n/a", "`tests/test_y.py`", "the export passes (Amendment 1)"))
    plan.edit("## Acceptance", AMEND)
    plan.rule("ok, add the export check", amendment="1")
    front, _ = approve.split(plan.path.read_text())
    assert sorted(front["amendments"]["1"]["acceptance"]) == ["A1", "A2", "L1", "M1"]
    root, cfg = config.load(plan)
    assert "acceptance: 4 row(s) held to the ruling of" in approve.show(plan.path.read_text(), root, REL, cfg, WHO)


def test_a_row_added_after_approval_is_refused_until_an_amendment_rules_on_it(plan):
    plan.rule()
    plan.path.write_text(at.add_row(plan.path.read_text(), "A2", "auto", "n/a", "`tests/test_y.py`", "the export passes"))
    (found,) = acceptance_failures(plan)
    assert "acceptance row A2 was added after the last ruling" in found and "## Amendment N: <title>" in found
    plan.edit("## Acceptance", AMEND)
    plan.rule("ok, add the export check", amendment="1")
    assert decide(plan)[0] == []


@pytest.mark.parametrize("old,new,said", [
    ("| L1 | local | PASS | repo | `tool --dry-run` | 0 rows changed | 0 rows |\n", "", "acceptance row L1 was removed"),
    ("| M1 | manual |", "| M1 | auto |", "acceptance row M1 changed after the last ruling: kind"),
    ('"Saved" banner', "a banner of some kind", "acceptance row M1 changed after the last ruling: expected"),
])
def test_a_row_removed_or_weakened_after_approval_is_refused(plan, old, new, said):
    plan.rule()
    plan.edit(old, new)
    (found,) = acceptance_failures(plan)
    assert said in found


def test_settling_a_row_is_not_a_change_and_an_old_approval_reads_its_table_as_before(plan):
    plan.rule()
    plan.path.write_text(at.set_status(plan.path.read_text(), "L1", "FAIL", "owner, 2026-03-03: 2 rows changed"))
    assert decide(plan)[0] == []
    text = plan.path.read_text()
    front, body = approve.split(text)
    del front["approved"]["acceptance"]                                           # recorded before H-8
    approve._write(plan.path, front, body)
    plan.path.write_text(at.add_row(plan.path.read_text(), "A2", "auto", "n/a", "x", "y"))
    assert acceptance_failures(plan) == []


def test_adding_a_row_to_an_approved_plan_says_it_needs_an_amendment(plan, capsys):
    plan.rule()
    at.main([str(plan.path), "--add", "A2", "auto", "--steps", "x", "--expected", "y"])
    out = capsys.readouterr().out
    assert "a requirement added after approval" in out and "amendment" in out
    assert acceptance_failures(plan)


# ------------------------------- H-18: propose, rows the gate can read, and a deferred amendment stays owed


def test_a_proposal_the_approval_records_meets_the_pickup_owed(owed):
    """A7: D-1-1 and D-1-2 are owed; the owner leaves one and proposes the other for a unit of its own."""
    owed.edit("| D-1-1 | fix_tested | leave (owner) | not now |\n",
              "| D-1-1 | fix_tested | propose (owner) | a unit of its own |\n| D-1-2 | close | leave (owner) | later |\n")
    owed.rule()
    rec = plan_gate.approval_record(owed.path.read_text())
    assert rec["proposed"] == ["D-1-1"] and rec["left"] == ["D-1-2", "D-1-4"]
    failures, notes = decide(owed)
    assert failures == [] and "pickup: owed 2, took 0, left by the owner 2" in notes


@pytest.mark.parametrize("old,new,said", [
    ("| D-1-1 | fix_tested | leave (owner) | not now |", "| D-1-1, D-1-2 | x | leave (owner) | both |",
     "names 2 deferrals; one id per row"),
    ("| D-1-1 | fix_tested | leave (owner) | not now |", "| D-1-1 | fix_tested | maybe | not now |",
     "the row for D-1-1 under `## Deferrals on the path` reads none of"),
    ("## Context", "## Context\nA9 is the check that proves it.\n", "names acceptance row A9, which the table"),
])
def test_approve_refuses_what_the_gate_cannot_read_and_writes_nothing(owed, old, new, said):
    """A8 (D-H-12-3)."""
    owed.edit(old, new)
    before = owed.path.read_text()
    with pytest.raises(ValueError, match="nothing was recorded") as e:
        owed.rule()
    assert said in str(e.value) and owed.path.read_text() == before


def test_an_amendment_naming_a_row_the_table_lacks_is_refused(plan):
    plan.rule()
    plan.edit("## Acceptance", "## Amendment 1: more\nProved by M7.\n\n## Acceptance")
    with pytest.raises(ValueError, match="acceptance row M7"):
        plan.rule("ok", amendment="1")


def _release(plan, log):
    (plan / "docs" / "history").mkdir(parents=True, exist_ok=True)
    (plan / "docs" / "history" / "change-log.md").write_text(log)
    plan.git("add", "-A")
    return decide(plan)[0]


def test_a_deferred_amendment_stays_owed_at_a_release(plan):
    """A10 (D-H-4-6)."""
    plan.edit("| L1 | local |", "| A2 | auto | PASS | n/a | (Amendment 1) the new check | it runs | 3 passed |\n| L1 | local |")
    plan.rule()
    plan.edit("## Acceptance", "## Amendment 1: a new check\nBuilt later, under A2.\n\n## Acceptance")
    plan.rule("not now", amendment="1", defer="D-9-9")
    entry = "- **2026-03-05** Unit 7\n  **Trigger:** [cause:planned files:src/app.py{res}] done\n{dec}"
    declared = "  **Deferred:** [D-9-9 blocked_by:owner cat:harness files:src/app.py] the new check\n"
    found = " ".join(_release(plan, "# Change log\n\n" + entry.format(res="", dec="")))
    assert "Amendment 1 was deferred under D-9-9, which no log declares" in found
    found = " ".join(_release(plan, "# Change log\n\n" + entry.format(res=" resolves:D-9-9", dec=declared)))
    assert "Amendment 1 was deferred under D-9-9, and this commit resolves it" in found
    found = " ".join(_release(plan, "# Change log\n\n" + entry.format(res="", dec=declared)))
    assert "Amendment 1 was deferred, and its acceptance row(s) A2 read PASS" in found
