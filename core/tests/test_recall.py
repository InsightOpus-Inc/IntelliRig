# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-16: the memory index, the recall refresh and the plan gate's checks of them (A4-A7, A9, A10, A17, A20)."""
import json
import os
import subprocess
from pathlib import Path

import pytest

from intellirig import approve, config, init, memory, plan_gate, rulings

RULE = """---
description: {desc}
transfer: craft
origin: ruled
enforcement: {{kind: prose, ref: judgment}}
trigger:
  - "{trig}"
{extra}occurrences: []
---
**The rule.** {desc}.
"""

PLAN = """---
name: unit-7-plan
approved:
  by: "t <t@example.com>"
  at: "{at}"
  message: "yes, build it"
---
# Unit 7: plan

## Context
Change `src/app.py` so that every schema migration ships with its rollback.
The markers are written as `<!-- refresh:auto:start -->` and `<!-- refresh:auto:end -->`.
## Do-not-repeat lookup
x
## Forbidden actions
x
## A: the change
x
{standing}## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | t | t | t |

## Post-implementation audit
x
## Release runbook: NONE
## Deferred: NONE
"""


def rule(repo, slug, desc, trig="editing code", extra='index: {section: Code, order: 1}\n'):
    (repo / "rig" / "rules" / f"{slug}.md").write_text(RULE.format(desc=desc, trig=trig, extra=extra), encoding="utf-8")


@pytest.fixture
def rig(repo, monkeypatch, tmp_path_factory):
    monkeypatch.setenv("INTELLIRIG_TRANSCRIPTS", str(tmp_path_factory.mktemp("none") / "x"))
    repo.configure(memory={"enforce": True})
    rule(repo, "migration-has-a-rollback", "every schema migration ships with its rollback", "adding a migration")
    rule(repo, "utc-timestamps", "timestamps are stored in UTC", "storing a time",
         extra='index: {section: Data, order: 2, hook: "times are UTC"}\n')
    rule(repo, "unfiled-one", "a rule nobody filed", extra="")
    return repo


def load(repo):
    return config.load(repo)


def test_the_index_holds_questions_standing_rulings_and_one_line_per_rule(rig):
    root, cfg = load(rig)
    rulings.ask(root, cfg, "publish", "publish the repository?", now="2026-12-01")
    rulings.record(root, cfg, "no-name", "name it?", "never name it", "2026-12-08T10:00:00Z", is_standing=True)
    memory.write(root, cfg)
    text = (rig / "rig" / "memory.md").read_text(encoding="utf-8")
    assert "- `publish`: publish the repository? (asked 2026-12-01)" in text
    assert '- 2026-12-08 `no-name`: "never name it"' in text
    assert text.index("### Code") < text.index("### Data") < text.index("### This project's rules")
    assert "## Unfiled" not in text
    assert "- `utc-timestamps`: times are UTC" in text and "- `unfiled-one`: a rule nobody filed" in text
    probs = memory.problems(root, cfg)
    assert [p for p in probs if p.startswith("INDEX")] == [
        "INDEX: unfiled-one has no `index: {section, order}`: run `rig regen`, which files it under "
        "\"This project's rules\""]
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    memory.write(root, cfg)
    assert memory.check(*load(rig))[0] == 0


def test_regen_files_a_projects_own_rule_and_nothing_else(rig):
    """H-16 Amendment 1, A22: what `rig regen` and `memory --write` run first (the whole of `rig regen` is in
    tests/test_bootstrap.py, a teammate's new rule)."""
    rule(rig, "filed-elsewhere", "a rule filed by hand", extra="index: {section: Data, order: 9}\n")
    root, cfg = load(rig)
    path, kept = rig / "rig" / "rules" / "unfiled-one.md", rig / "rig" / "rules" / "filed-elsewhere.md"
    before, kept_before = path.read_bytes(), kept.read_bytes()
    assert memory.check(root, cfg)[0] != 0
    assert memory.file_own(root, cfg) == ["unfiled-one"]
    memory.write(*load(rig))
    after = path.read_bytes()
    lines_before, lines_after = before.decode().splitlines(), after.decode().splitlines()
    assert [ln for ln in lines_after if ln not in lines_before] == [
        "index: {section: \"This project's rules\", order: 1}"] and len(lines_after) == len(lines_before) + 1
    assert kept.read_bytes() == kept_before
    assert memory.check(*load(rig))[0] == 0
    text = (rig / "rig" / "memory.md").read_text(encoding="utf-8")
    assert text.index("### This project's rules") < text.index("- `unfiled-one`: a rule nobody filed")
    assert memory.file_own(*load(rig)) == [] and path.read_bytes() == after                 # never refiled


def test_filing_keeps_the_line_endings_and_refuses_a_file_with_no_frontmatter():
    text = "---\r\ndescription: d\r\n---\r\nbody\r\n"
    assert memory.file_text(text, 4) == "---\r\ndescription: d\r\nindex: {section: \"This project's rules\", order: 4}\r\n---\r\nbody\r\n"
    assert memory.file_text("no frontmatter\n", 1) is None


def test_the_index_over_budget_or_stale_fails(rig):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    root, cfg = load(rig)
    memory.write(root, cfg)
    rulings.ask(root, cfg, "q2", "a new question")
    assert any("rig/memory.md is stale" in p for p in memory.problems(root, cfg))
    for n in range(6):                                    # the smallest budget config accepts, then outgrow it
        rule(rig, f"long-one-{n}", "a rule with a long key line " + "x" * 200,
             extra=f"index: {{section: Code, order: {10 + n}}}\n")
    rig.configure(memory={"enforce": True, "index_budget": 1000})
    root, cfg = load(rig)
    memory.write(root, cfg)
    over = [p for p in memory.problems(root, cfg) if "over memory.index_budget" in p]
    assert len(over) == 1 and "(1000)" in over[0]


def test_a_resident_rule_and_a_canary_need_their_line(rig):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    root, cfg = load(rig)
    memory.write(root, cfg)
    (rig / "rig" / "records" / "recall-canaries.json").write_text('{"canaries": ["utc-timestamps"]}')
    text = (rig / "rig" / "memory.md").read_text(encoding="utf-8")
    (rig / "rig" / "memory.md").write_text(text.replace("- `utc-timestamps`: times are UTC\n", ""), encoding="utf-8")
    res = {r.n: r for r in memory.health(root, cfg)}
    assert res[3].status == "FAIL" and any("utc-timestamps: resident, and has no line" in ln for ln in res[3].lines)
    assert res[5].status == "FAIL" and any("utc-timestamps: the canary's route did not deliver it" in ln
                                           for ln in res[5].lines)
    memory.write_index(root, cfg)
    res = {r.n: r for r in memory.health(root, cfg)}
    assert res[3].status == "PASS" and res[5].status == "PASS"


def test_this_repositorys_release_run_stops_on_a_health_fail_and_not_on_a_warn(rig, monkeypatch, capsys):
    """H-17, A11: the `memory health` run of this repository's own level 2, as a release runs it."""
    from intellirig import gates

    source = Path(__file__).resolve().parents[2]
    (run,) = [r for r in json.loads((source / "rig.config.json").read_text(encoding="utf-8"))["release"]["level2"]
              if r["label"] == "memory health"]
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    rig.configure(memory={"enforce": True}, release={"level2": [run]})
    root, cfg = load(rig)
    memory.write(root, cfg)
    monkeypatch.chdir(rig)
    monkeypatch.setenv("PYTHONPATH", str(source / "core"))
    monkeypatch.setenv("RIG_FULL", "1")
    text = (rig / "rig" / "memory.md").read_text(encoding="utf-8")
    (rig / "rig" / "memory.md").write_text(text.replace("- `utc-timestamps`: times are UTC\n", ""), encoding="utf-8")
    capsys.readouterr()
    assert gates.Runner(*load(rig)).main() == 1                                  # a resident rule lost its line
    out = capsys.readouterr().out
    assert "FAIL memory health" in out and "commit blocked" in out
    memory.write_index(*load(rig))
    assert {r.n: r.status for r in memory.health(*load(rig))}[5] == "WARN"       # no canaries named: a WARN only
    assert gates.Runner(*load(rig)).main() == 0
    assert "ok   memory health" in capsys.readouterr().out


def test_init_imports_the_index_or_carries_a_copy(rig):
    cfg = config._merge(config.DEFAULTS, {"owner_role": "owner"})
    claude = init.instruction_section(cfg, imports=True)
    other = init.instruction_section(cfg, imports=False)
    assert "\n@rig/memory.md\n" in claude and "@rig/memory.md" not in other and "between its markers" in other
    for duty in ("A settled\n  ruling is never raised again", "true as of\n  its date", "After compaction",
                 "rig memory --refresh"):
        assert duty in claude
    (rig / "AGENTS.md").write_text("# Agents\n\n" + other + "\n" + init.index_block(), encoding="utf-8")
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    root, c = load(rig)
    memory.write(root, c)
    agents = (rig / "AGENTS.md").read_text(encoding="utf-8")
    assert "- `utc-timestamps`: times are UTC" in agents and agents.startswith("# Agents")
    assert memory.check(root, c)[0] == 0
    rulings.ask(root, c, "q", "open?")
    memory.write_index(root, c)
    assert "- `q`: open?" in (rig / "AGENTS.md").read_text(encoding="utf-8")


def plan(rig, at="2026-12-10T10:00:00Z", standing="## Standing rulings: NONE\n"):
    p = rig / "docs" / "records" / "plans" / "unit-7-plan.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(PLAN.format(at=at, standing=standing), encoding="utf-8")
    (rig / "src").mkdir(exist_ok=True)
    (rig / "src" / "app.py").write_text("x = 1\n")
    return p


def test_the_refresh_writes_replaces_and_halts_on_a_changed_rule(rig):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    rig.configure(memory={"enforce": True}, paths={"rules": "rig/rules"})
    root, cfg = load(rig)
    memory.write(root, cfg)
    p = plan(rig)
    before = approve.fingerprints(p.read_text(encoding="utf-8"), cfg)[0]
    rows = memory.refresh(root, cfg, p, now="2026-12-10T11:00:00Z")
    text = p.read_text(encoding="utf-8")
    assert "migration-has-a-rollback" in [r["slug"] for r in rows] and text.count(memory.REFRESH_START) == 2
    assert "## Recall refresh" in text and approve.fingerprints(text, cfg)[0] == before   # outside the seal
    memory.refresh(root, cfg, p, now="2026-12-10T12:00:00Z")
    again = p.read_text(encoding="utf-8")
    assert again.count("## Recall refresh") == 1 and "12:00:00Z" in again and "11:00:00Z" not in again
    rule(rig, "migration-has-a-rollback", "every migration ships with its rollback, tested", "adding a migration")
    with pytest.raises(ValueError, match="migration-has-a-rollback: its text is not its latest manifest row"):
        memory.refresh(root, cfg, p)


def test_the_plan_gate_wants_a_current_refresh_after_refresh_from(rig):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    rig.configure(memory={"enforce": True, "refresh_from": "2026-12-09"}, plan={"enforce": True})
    root, cfg = load(rig)
    memory.write(root, cfg)
    p = plan(rig)
    probs = plan_gate.plan_problems(p, root, cfg)[0]
    assert any("no recall refresh" in x for x in probs)
    memory.refresh(root, cfg, p)
    assert plan_gate.plan_problems(p, root, cfg)[0] == []
    rule(rig, "migration-has-a-rollback", "every migration ships with its rollback, tested", "adding a migration")
    memory.write(root, cfg)
    assert any("served migration-has-a-rollback" in x and "changed since" in x
               for x in plan_gate.plan_problems(p, root, cfg)[0])
    old = plan(rig, at="2026-12-01T10:00:00Z")                    # approved before refresh_from
    assert plan_gate.plan_problems(old, root, cfg)[0] == []


def test_the_plan_gate_wants_standing_rulings_after_standing_from(rig):
    rig.configure(plan={"enforce": True, "standing_from": "2026-12-09"})
    root, cfg = load(rig)
    p = plan(rig, standing="")
    assert any("no `## Standing rulings` section" in x for x in plan_gate.plan_problems(p, root, cfg)[0])
    p = plan(rig)
    assert plan_gate.plan_problems(p, root, cfg)[0] == []
    p = plan(rig, at="2026-12-01T10:00:00Z", standing="")
    assert plan_gate.plan_problems(p, root, cfg)[0] == []


def commit(repo, msg, when):
    env = {**os.environ, "GIT_COMMITTER_DATE": f"{when}T12:00:00+00:00", "GIT_AUTHOR_DATE": f"{when}T12:00:00+00:00"}
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m", msg], cwd=repo, check=True, capture_output=True, env=env)


def standing_route(root, cfg, slug):
    doc = rulings.load(root, cfg)
    doc["rulings"].append({"id": f"route:{slug}", "date": "2026-03-01", "ruling": "the replay proved it",
                           "standing": True})
    rulings.save(root, cfg, doc)


def test_a_session_given_a_cut_file_fails_check_6(rig, monkeypatch, tmp_path):
    folder = tmp_path / "t"
    folder.mkdir()
    monkeypatch.setenv("INTELLIRIG_TRANSCRIPTS", str(folder))
    root, cfg = load(rig)
    said = {"type": "assistant", "timestamp": "2026-12-09T10:00:00Z",
            "message": {"content": [{"type": "text", "text": "rig/memory.md was truncated, I think"}]}}
    (folder / "a.jsonl").write_text(json.dumps(said) + "\n", encoding="utf-8")
    assert memory.outside_the_repository(root, cfg, home=tmp_path).status != "FAIL"     # the agent saying so
    given = {"type": "system", "timestamp": "2026-12-09T11:00:00Z",
             "content": "CLAUDE.md is 40000 characters: only the first 25000 characters were loaded"}
    (folder / "b.jsonl").write_text(json.dumps(given) + "\n", encoding="utf-8")
    r = memory.outside_the_repository(root, cfg, home=tmp_path)
    assert r.status == "FAIL" and any("a session on 2026-12-09 (b.jsonl)" in ln for ln in r.lines)


def test_check_6_reads_within_a_line_of_the_decoded_record(rig, monkeypatch, tmp_path):
    """H-17 A10, D-H-16-3: the git-status snapshot of 2026-12-09 that opened a session (its shape, with the
    paths and the email made up) lists rig/memory.md and, lines later, says the status was truncated."""
    folder = tmp_path / "t"
    folder.mkdir()
    monkeypatch.setenv("INTELLIRIG_TRANSCRIPTS", str(folder))
    root, cfg = load(rig)
    status = ("Current branch: main\n\nStatus:\nM  CLAUDE.md\nA  rig/memory.md\nM  rig/records/causal-graph.json\n"
              "M  src/app.py\n... (truncated because it exceeds 2k characters. If you need more information, run "
              "\"git status\" using Bash)\n\nRecent commits:\nabc1234 H-1: start")
    snapshot = {"type": "attachment", "timestamp": "2026-12-09T15:00:00Z", "isSidechain": False,
                "attachment": {"type": "context", "context": {"userEmail": "someone@example.com", "gitStatus": status}},
                "rendered": [{"content": "# gitStatus\n" + status}], "renderedRole": "user"}
    guidance = {"type": "system", "timestamp": "2026-12-09T15:01:00Z",
                "content": "- `MEMORY.md` is always loaded into your conversation context, and lines after 200 will "
                           "be truncated, so keep the index concise"}
    (folder / "a.jsonl").write_text(json.dumps(snapshot) + "\n" + json.dumps(guidance) + "\n", encoding="utf-8")
    assert '\\n' in json.dumps(snapshot)                  # encoded, the snapshot is one line: what the check misread
    r = memory.outside_the_repository(root, cfg, home=tmp_path)
    assert r.status != "FAIL", r.lines
    cut = {"type": "system", "timestamp": "2026-12-09T16:00:00Z",
           "content": "Note: CLAUDE.md is 40000 characters: only the first 25000 characters were loaded"}
    (folder / "b.jsonl").write_text(json.dumps(cut) + "\n", encoding="utf-8")
    r = memory.outside_the_repository(root, cfg, home=tmp_path)
    assert r.status == "FAIL" and [ln for ln in r.lines if "a session on" in ln] == [
        ln for ln in r.lines if "(b.jsonl)" in ln], r.lines


def test_a_rule_leaves_the_index_only_by_ruling_and_never_when_the_replay_missed_it(rig, monkeypatch):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="recall: task\n")
    root, cfg = load(rig)
    memory.write(root, cfg)
    assert any(p.startswith("ROUTE: unfiled-one declares recall task") for p in memory.problems(root, cfg))
    assert "unfiled-one" not in memory.index_lines(root, cfg)
    standing_route(root, cfg, "unfiled-one")
    memory.write(root, cfg)
    assert not any(p.startswith("ROUTE") for p in memory.problems(root, cfg))
    monkeypatch.setattr(memory, "replay", lambda r, c: {"verdict": {"unfiled-one": "missed by every route: stays resident"}})
    assert any("unfiled-one has left the index, and the replay says" in p for p in memory.problems(root, cfg))


def test_check_7_wants_each_needed_rule_resident_or_refreshed(rig):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="recall: task\n")
    rig.configure(memory={"enforce": True, "refresh_from": "2026-03-01"}, grammar={"adopted": "2026-01-01"})
    root, cfg = load(rig)
    standing_route(root, cfg, "unfiled-one")
    memory.write(root, cfg)
    log = rig / "docs" / "history" / "change-log.md"
    plans = rig / "docs" / "records" / "plans"
    plans.mkdir(parents=True)
    log.parent.mkdir(parents=True)
    log.write_text("# Change log\n\n")
    commit(rig, "base", "2026-03-01")
    (plans / "p1.md").write_text("# P1\n\n## Context\nx\n")
    e1 = ("- **2026-03-05** One\n  **Trigger:** [cause:incident pattern:unfiled-one,utc-timestamps "
          "plan:docs/records/plans/p1.md] x\n\n")
    log.write_text("# Change log\n\n" + e1)
    commit(rig, "one", "2026-03-05")
    block = "\n".join([memory.REFRESH_START, "| rule | route | sha256 |", "|---|---|---|",
                       f"| unfiled-one | task | {'0' * 64} |", memory.REFRESH_END])
    (plans / "p2.md").write_text(f"# P2\n\n## Context\nx\n\n## Recall refresh\n\n{block}\n")
    e2 = "- **2026-03-09** Two\n  **Trigger:** [cause:incident pattern:unfiled-one plan:docs/records/plans/p2.md] y\n\n"
    log.write_text("# Change log\n\n" + e2 + e1)
    commit(rig, "two", "2026-03-09")
    r = memory.refresh_against_need(root, cfg)
    assert r.status == "FAIL" and len([ln for ln in r.lines if ln.startswith("FAIL")]) == 1
    assert any("needed unfiled-one, which was neither resident nor in its plan's refresh block" in ln for ln in r.lines)


def test_check_8_names_each_route_change_and_fails_one_without_a_ruling(rig):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    root, cfg = load(rig)
    memory.write(root, cfg)
    first = memory.write_record(root, cfg, memory.health(root, cfg), memory.corpus_now(root, cfg), "2026-12-09T10:00:00Z")
    assert first.name == "2026-12-09.md" and '"unfiled-one": "always"' in first.read_text(encoding="utf-8")
    rule(rig, "unfiled-one", "a rule nobody filed", extra="recall: task\n")
    memory.write(root, cfg)
    results = memory.health(root, cfg)
    second = memory.write_record(root, cfg, results, memory.corpus_now(root, cfg), "2026-12-09T11:00:00Z")
    assert second.name == "2026-12-09-2.md"
    assert "FAIL unfiled-one: always -> task since 2026-12-09.md, with no standing ruling route:unfiled-one" in \
        second.read_text(encoding="utf-8")
    standing_route(root, cfg, "unfiled-one")
    r = memory.route_changes(root, cfg, memory.corpus_now(root, cfg), before={"unfiled-one": "always"}, since="x")
    assert r.status == "PASS" and any("ruling route:unfiled-one" in ln for ln in r.lines)


def test_check_9_compares_the_memory_duties_before_and_after(rig):
    rig.configure(memory={"refresh_from": "2026-12-09"})
    root, cfg = load(rig)
    series = rig / "docs" / "records" / "scorecards" / "adherence.jsonl"
    series.parent.mkdir(parents=True)

    def rows(after_k):
        out = [{"unit": f"u{i}", "date": "2026-12-01", "A": {"two_strike": {"k": 1, "n": 1}, "plan": {"k": 1, "n": 1}}}
               for i in range(3)]
        out += [{"unit": "v", "date": "2026-12-10", "A": {"two_strike": {"k": after_k, "n": 1}, "plan": {"k": 1, "n": 1}}}]
        series.write_text("".join(json.dumps(r) + "\n" for r in out))
    rows(0)
    assert memory.duties_since_refresh(root, cfg).status == "FAIL"
    rows(1)
    assert memory.duties_since_refresh(root, cfg).status == "PASS"


def test_check_10_holds_every_baseline_rule_in_the_index(rig):
    rule(rig, "unfiled-one", "a rule nobody filed", extra="index: {section: Code, order: 3}\n")
    root, cfg = load(rig)
    memory.write(root, cfg)
    commit(rig, "install", "2026-03-01")
    rig.configure(memory={"enforce": True, "baseline": "install"})
    root, cfg = load(rig)
    rule(rig, "unfiled-one", "a rule nobody filed, reworded", extra="index: {section: Code, order: 3}\n")
    memory.write(root, cfg)
    rows = memory.load_manifest(rig / cfg["paths"]["rules_manifest"])
    corpus = memory.corpus_now(root, cfg)
    assert memory.baseline(root, cfg) and memory.equivalence_with_baseline(root, cfg, corpus, rows).status == "PASS"
    (rig / "rig" / "rules" / "utc-timestamps.md").unlink()
    memory.write(root, cfg)
    r = memory.equivalence_with_baseline(root, cfg, memory.corpus_now(root, cfg), rows)
    assert r.status == "FAIL" and any("utc-timestamps, in the baseline, is gone with no ruling" in ln for ln in r.lines)


def test_init_sets_the_baseline_to_the_install_commit():
    assert '"baseline": "install"' in (Path(init.__file__)).read_text(encoding="utf-8")


def test_conflicts_lists_every_ruling_and_a_record_calling_a_closed_question_open(rig):
    from intellirig import librarian
    root, cfg = load(rig)
    rulings.ask(root, cfg, "publish", "publish?", now="2026-12-01")
    rulings.record(root, cfg, "r-publish", "publish?", "yes, publish", "2026-12-02T10:00:00Z", closes="publish")
    rulings.record(root, cfg, "r-name", "name it?", "never", "2026-12-02T11:00:00Z", is_standing=True)
    rec = rig / "docs" / "records" / "handoff.md"
    rec.parent.mkdir(parents=True, exist_ok=True)
    rec.write_text('---\nlibrarian:\n  class: record\n  as_of: "2026-12-01"\n---\n# Handoff\n\n'
                   "- `publish` is still open: ask the owner.\n", encoding="utf-8")
    got = librarian.conflicts(root, cfg)
    assert [r["id"] for r in got["rulings"]] == ["r-publish", "r-name"] and got["rulings"][1]["standing"]
    (item,) = [i for i in got["open"] if i["kind"] == "record-calls-a-closed-question-open"]
    assert "lists `publish` as open; ruling r-publish closed it on 2026-12-02" in item["detail"]
    assert not any("closed question" in p or "closed-question" in p for p in librarian.problems(root, cfg))


def test_a_proposed_as_of_is_the_utc_day_of_the_commit(rig):
    from intellirig import librarian
    (rig / "n.md").write_text("x\n")
    env = {**os.environ, "GIT_AUTHOR_DATE": "2026-11-30T17:13:58-08:00", "GIT_COMMITTER_DATE": "2026-11-30T17:13:58-08:00"}
    subprocess.run(["git", "add", "n.md"], cwd=rig, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m", "n"], cwd=rig, check=True, capture_output=True, env=env)
    assert librarian._git_date(rig, "n.md") == "2026-12-01"


def test_a_marker_quoted_in_prose_is_not_a_refresh_block():
    text = "a `<!-- refresh:auto:start -->` quote\nsealed text\nand `<!-- refresh:auto:end -->`\n"
    assert memory.refresh_span(text) is None and memory.strip_refresh(text) == text
