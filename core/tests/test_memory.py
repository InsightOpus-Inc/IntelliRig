# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Memory: the append-only manifest, recall routes, ranking rules for a task,
the health check, and the replay against the corpus as it stood."""
import json
import os
import subprocess

import pytest

from intellirig import causal_graph as cg, config, memory

RULE = """---
description: {desc}
transfer: craft
origin: ruled
enforcement: {enf}
trigger:
{trig}
{idx}{extra}occurrences: []
---
{body}
"""


def rule(repo, slug, desc, trig=("editing code",), enf="{kind: prose, ref: judgment}", extra="", body="**The rule.** Do it.",
         idx="index: {section: Code, order: 1}\n"):
    p = repo / "rig" / "rules" / f"{slug}.md"
    p.write_text(RULE.format(desc=desc, enf=enf, trig="\n".join(f"  - \"{t}\"" for t in trig), extra=extra, idx=idx, body=body))
    return p


def commit(repo, msg, when="2026-03-01"):
    env = {**os.environ, "GIT_COMMITTER_DATE": f"{when}T12:00:00+00:00", "GIT_AUTHOR_DATE": f"{when}T12:00:00+00:00"}
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m", msg], cwd=repo, check=True, capture_output=True, env=env)


@pytest.fixture
def corpus(repo):
    repo.configure(memory={"enforce": True})
    rule(repo, "guard-matches-the-call", "a guard that matches prose fires on a comment",
         trig=("writing a guard that searches source text", "a regex over code"))
    rule(repo, "migration-has-a-rollback", "every schema migration ships with its rollback",
         trig=("adding a database migration", "changing a column"),
         body="**The rule.** Write the down migration first. Test it against a copy of the schema.")
    rule(repo, "utc-timestamps", "timestamps are stored in UTC", trig=("storing a time",))
    return repo


def load(repo):
    return config.load(repo)


def route_rulings(repo, *slugs):
    """The owner's standing rulings that let each rule leave the index (H-16, decision 7)."""
    path = repo / "rig" / "records" / "rulings.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = json.loads(path.read_text()) if path.is_file() else {"rulings": []}
    doc["rulings"] += [{"id": f"route:{s}", "date": "2026-03-01", "ruling": "the replay proved it", "standing": True}
                       for s in slugs]
    path.write_text(json.dumps(doc))


# ------------------------------------------------------------------- manifest

def test_the_gate_needs_every_rule_hashed_and_write_appends(corpus):
    code, lines = memory.check(*load(corpus))
    assert code == 1 and sum("has no manifest row" in ln for ln in lines) == 3
    added = memory.write(*load(corpus), now="2026-03-01T00:00:00Z")
    assert [(r["slug"], r["version"], r["supersedes"]) for r in added][0] == ("guard-matches-the-call", 1, None)
    code, lines = memory.check(*load(corpus))
    assert code == 0 and "3 rules, every one hashed" in lines[-1]
    assert memory.write(*load(corpus)) == []                              # nothing changed: nothing appended


def test_an_edit_outside_the_write_path_is_an_integrity_failure(corpus):
    memory.write(*load(corpus))
    p = corpus / "rig/rules/utc-timestamps.md"
    first = p.read_text()
    p.write_text(first + "\nA new paragraph.\n")
    assert any("utc-timestamps matches no recorded version" in ln for ln in memory.check(*load(corpus))[1])
    (added,) = memory.write(*load(corpus))
    assert added["version"] == 2 and added["supersedes"] == memory.sha_of(first)
    p.write_text(first)                                                   # put the old text back by hand
    assert any("matches older version 1 (reverted?)" in ln for ln in memory.check(*load(corpus))[1])


def test_line_endings_do_not_change_a_hash(corpus):
    memory.write(*load(corpus))
    p = corpus / "rig/rules/utc-timestamps.md"
    p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
    assert memory.check(*load(corpus))[0] == 0


def test_a_deleted_rule_is_forgotten_until_a_ruling_retires_it(corpus):
    memory.write(*load(corpus))
    (corpus / "rig/rules/utc-timestamps.md").unlink()
    lines = memory.check(*load(corpus))[1]
    assert any(ln.startswith("FAIL FORGOTTEN: utc-timestamps is in the manifest (v1)") for ln in lines)
    (corpus / "rig/records/rulings.json").write_text(json.dumps({"rulings": [
        {"id": "forgotten:utc-timestamps", "date": "2026-03-05", "ruling": "the platform now enforces it"}]}))
    assert any("rig/memory.md is stale" in ln for ln in memory.check(*load(corpus))[1])  # its line is still there
    memory.write(*load(corpus))
    assert memory.check(*load(corpus))[0] == 0
    assert any("utc-timestamps was retired by a recorded ruling" in ln for r in memory.health(*load(corpus)) for ln in r.lines)


def test_the_committed_manifest_is_append_only(corpus):
    memory.write(*load(corpus))
    commit(corpus, "manifest")
    path = corpus / "rig/records/rules-manifest.json"
    data = json.loads(path.read_text())
    data["rows"][0]["sha256"] = "0" * 64
    path.write_text(json.dumps(data))
    lines = memory.check(*load(corpus))[1]
    assert any("REWRITTEN: committed row guard-matches-the-call v1 was altered" in ln for ln in lines)
    data["rows"] = data["rows"][1:]
    path.write_text(json.dumps(data))
    assert any("v1 is missing; the manifest is append-only" in ln for ln in memory.check(*load(corpus))[1])
    path.write_text("{broken")
    assert memory.check(*load(corpus))[0] == 1 and "UNREADABLE" in memory.check(*load(corpus))[1][0]


def test_not_enforced_reports_and_passes(corpus):
    corpus.configure()
    code, lines = memory.check(*load(corpus))
    assert code == 0 and "not enforced" in lines[-1] and "4 problem(s) would fail" in lines[-1]   # 3 rows, no index


# --------------------------------------------------------------------- routes

@pytest.mark.parametrize("extra, enf, needle", [
    ("recall: sometimes\n", None, "is not one of always, file, task, mechanism, authority"),
    ("recall: {file: [src/gone.py]}\n", None, "path 'src/gone.py' does not exist, so the cue can never fire"),
    ("recall: {file: []}\n", None, "recall.file names no paths"),
    ("recall: {mechanism: python -m x}\n", None, "needs a promoted rule"),
    ("recall: {mechanism: python -m x}\n", "{kind: gate, ref: python -m y}", "is not the rule's own enforcement.ref"),
    ("recall: {authority: pricing}\n", None, "is neither a file nor a registered topic"),
    ("recall: {task: soon}\n", None, "recall 'task' takes no value"),
])
def test_a_declared_route_that_cannot_deliver_fails(corpus, extra, enf, needle):
    rule(corpus, "probe", "a probe rule", extra=extra, enf=enf or "{kind: prose, ref: judgment}")
    memory.write(*load(corpus))
    code, lines = memory.check(*load(corpus))
    assert code == 1 and any(needle in ln for ln in lines), lines


def test_routes_that_resolve_pass_and_the_default_is_resident(corpus):
    (corpus / "src").mkdir()
    (corpus / "src/billing.py").write_text("x = 1\n")
    (corpus / "rig/records").mkdir(parents=True, exist_ok=True)
    (corpus / "rig/records/topics.json").write_text(json.dumps(
        {"pricing": {"authority": {"kind": "code", "ref": "src/billing.py"}}}))
    rule(corpus, "a", "file routed", extra="recall: {file: [src/billing.py]}\n")
    rule(corpus, "b", "task routed", extra="recall: task\n")
    rule(corpus, "c", "by its gate", extra="recall: {mechanism: python -m x}\n", enf="{kind: gate, ref: python -m x}")
    rule(corpus, "d", "a fact", extra="recall: {authority: pricing}\n")
    memory.write(*load(corpus))
    lines = memory.check(*load(corpus))[1]                  # leaving the index takes a ruling (H-16, decision 7)
    assert sorted(ln.split()[2] for ln in lines if "FAIL ROUTE" in ln) == ["a", "b", "c", "d"]
    route_rulings(corpus, "a", "b", "c", "d")
    memory.write(*load(corpus))                             # the standing rulings go into the index
    assert memory.check(*load(corpus))[0] == 0
    assert memory.route({}) == ("always", None) and memory.route({"recall": {"file": ["x"]}}) == ("file", ["x"])
    # The file route is real: the lookup an agent runs before editing returns the rule.
    graph = cg.build(*load(corpus))
    assert "rule:a" in graph["file_index"]["src/billing.py"]
    assert any("[RULE ] a " in ln for ln in cg.query_files(graph, ["src/billing.py"]))


# -------------------------------------------------------------------- ranking

def test_an_action_shaped_query_reaches_the_rule_and_triggers_weigh_double(corpus):
    root, cfg = load(corpus)
    rows = memory.for_task(root, cfg, "adding a database migration that renames a column")
    assert rows[0]["slug"] == "migration-has-a-rollback" and rows[0]["trigger"][0] == "adding a database migration"
    body_only = memory.for_task(root, cfg, "test against a copy of the schema")[0]
    trigger = memory.for_task(root, cfg, "changing something")[0]
    assert body_only["slug"] == trigger["slug"] == "migration-has-a-rollback"
    assert memory.for_task(root, cfg, "zebra crossing") == []
    assert "Describe the ACTION in verbs" in memory.render_ranked([], "payments feature")
    text = memory.render_ranked(rows, "adding a database migration")
    assert "when: adding a database migration" in text and "lexical overlap" in text


def test_a_word_shared_by_every_rule_is_worth_little(corpus):
    root, cfg = load(corpus)
    for i in range(4):
        rule(corpus, f"filler-{i}", "unrelated", trig=("adding a widget",))
    rows = memory.for_task(root, cfg, "adding a database migration")
    assert rows[0]["slug"] == "migration-has-a-rollback" and rows[0]["score"] > 2 * rows[1]["score"]


def test_files_the_record_ties_to_a_rule_boost_it(corpus):
    (corpus / "src").mkdir()
    (corpus / "src/a.py").write_text("x = 1\n")
    log = corpus / "docs/history/change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Change log\n\n- **2026-03-01** Guard\n  **Trigger:** [cause:incident pattern:utc-timestamps files:src/a.py] x\n")
    root, cfg = load(corpus)
    assert memory.rule_files(cg.build(root, cfg)) == {"utc-timestamps": {"src/a.py"}}
    plain = memory.for_task(root, cfg, "storing a time")[0]["score"]
    assert memory.for_task(root, cfg, "storing a time", ["./src/a.py"])[0]["score"] > plain
    assert memory.for_task(root, cfg, "unrelated words entirely", ["src/a.py"])[0]["slug"] == "utc-timestamps"


def test_the_command_line(corpus, monkeypatch, capsys):
    monkeypatch.chdir(corpus)
    assert memory.main(["--write"]) == 0 and "3 new version(s)" in capsys.readouterr().out
    assert memory.main([]) == 0
    assert memory.main(["--for-task", "adding a database migration", "--limit", "1"]) == 0
    assert "1 rule(s) for: adding a database migration" in capsys.readouterr().out.splitlines()[-6]
    assert memory.main(["--health"]) == 0 and "memory health: WARN" in capsys.readouterr().out      # no canaries named


# --------------------------------------------------------------------- health

def test_health_passes_a_sound_corpus_and_names_each_failure(corpus):
    (corpus / "src").mkdir()
    (corpus / "src/billing.py").write_text("x = 1\n")
    rule(corpus, "a", "file routed", extra="recall: {file: [src/billing.py]}\n")
    rule(corpus, "b", "task routed for refunds", trig=("issuing a refund",), extra="recall: task\n")
    (corpus / "rig/records").mkdir(parents=True, exist_ok=True)
    (corpus / "rig/records/recall-canaries.json").write_text(json.dumps({"canaries": ["a", "utc-timestamps"]}))
    memory.write(*load(corpus))
    results = memory.health(*load(corpus))
    assert [r.status for r in results] == ["PASS"] * 10, memory.render_health(results)
    assert "routes: always 3, file 1, task 1" in results[2].lines[0] and "2 canaries exercised" in results[4].lines[0]

    # A task-routed rule whose triggers no longer distinguish it is not delivered.
    corpus.configure(memory={"enforce": True, "replay_top": 1})
    rule(corpus, "b", "task routed", trig=("storing a time",), extra="recall: task\n")
    rule(corpus, "utc-timestamps", "timestamps are stored in UTC", trig=("storing a time",),
         body="**The rule.** Storing a time means storing a time in UTC.")
    (corpus / "rig/records/recall-canaries.json").write_text(json.dumps({"canaries": ["a", "nope"]}))
    results = memory.health(*load(corpus))
    text = memory.render_health(results)
    assert [r.status for r in results] == ["FAIL", "PASS", "PASS", "FAIL", "FAIL", "PASS"] + ["PASS"] * 4, text
    assert "b: ranking rules for its own triggers does not put it in the top 1" in text
    assert "nope is named as a canary and no such rule exists" in text and text.endswith("memory health: FAIL")


def test_health_fails_a_rule_deleted_after_the_baseline(corpus):
    memory.write(*load(corpus))
    commit(corpus, "base")
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=corpus, capture_output=True, text=True).stdout.strip()
    (corpus / "rig/rules/utc-timestamps.md").unlink()
    commit(corpus, "delete", "2026-03-02")
    corpus.configure(memory={"enforce": True, "baseline": base})
    lost = memory.health(*load(corpus))[1]
    assert lost.status == "FAIL" and any("utc-timestamps.md was deleted after the baseline" in ln for ln in lost.lines)


# --------------------------------------------------------------------- replay

def test_replay_judges_each_route_against_the_corpus_as_it_stood(corpus):
    corpus.configure(memory={"replay_top": 2}, grammar={"adopted": "2026-01-01"})
    (corpus / "src").mkdir()
    (corpus / "src/guard.py").write_text("x = 1\n")
    log = corpus / "docs/history/change-log.md"
    log.parent.mkdir(parents=True)
    head = "# Change log\n\n"
    plan = corpus / "docs/records/plans/p2-plan.md"
    plan.parent.mkdir(parents=True)
    log.write_text(head)
    commit(corpus, "base", "2026-03-01")

    # Unit 1 strikes a rule that exists, with no plan: the task route cannot be judged.
    e1 = "- **2026-03-05** First\n  **Trigger:** [cause:incident pattern:guard-matches-the-call files:src/guard.py] x\n\n"
    (corpus / "src/guard.py").write_text("x = 2\n")
    log.write_text(head + e1)
    (corpus / "rig/records").mkdir(parents=True, exist_ok=True)
    (corpus / "rig/records/causal-graph.json").write_text(cg.to_text(cg.build(*load(corpus))))
    commit(corpus, "one", "2026-03-05")

    # Unit 2 strikes it again under a plan whose Context describes the work, and
    # strikes a rule written in the same commit: a birth.
    plan.write_text("# P2\n\n## Context\n\nWriting a guard that searches source text with a regex over code.\n\n## Acceptance\n")
    rule(corpus, "born-today", "a rule compiled by this unit")
    e2 = ("- **2026-03-09** Second\n  **Trigger:** [cause:incident pattern:guard-matches-the-call,born-today "
          "plan:docs/records/plans/p2-plan.md files:src/guard.py] y\n\n")
    (corpus / "src/guard.py").write_text("x = 3\n")
    log.write_text(head + e2 + e1)
    (corpus / "rig/records/causal-graph.json").write_text(cg.to_text(cg.build(*load(corpus))))
    commit(corpus, "two", "2026-03-09")

    res = memory.replay(*load(corpus))
    rows = {(r["date"], r["slug"]): r for r in res["rows"]}
    first = rows[("2026-03-05", "guard-matches-the-call")]
    # Before unit 1 nothing tied the rule to src/guard.py, so the file route could not have fired.
    assert (first["file"], first["task"], first["mechanism"]) == (False, None, False)
    second = rows[("2026-03-09", "guard-matches-the-call")]
    assert (second["file"], second["task"], second["mechanism"]) == (True, True, False)   # unit 1's strike tied the file
    assert rows[("2026-03-09", "born-today")]["birth"] is True
    assert res["per_rule"]["guard-matches-the-call"] == {"needs": 2, "births": 0, "file": 1, "task": 1,
                                                         "task_evaluated": 1, "mechanism": 0}
    assert res["verdict"] == {"born-today": "unproven: no replayable need",
                              "guard-matches-the-call": "missed by every route: stays resident"}   # one miss is enough
    text = memory.render_replay(res)
    assert "BIRTH: the rule did not exist yet" in text and "file no  task n/a mechanism no" in text


def test_a_rule_the_audit_answers_is_a_need_of_the_unit(corpus):
    """A15 (R10): the entry strikes one rule, and its audit answers another; both are needs."""
    corpus.configure(memory={"replay_top": 2}, grammar={"adopted": "2026-01-01"})
    (corpus / "src").mkdir()
    (corpus / "src/guard.py").write_text("x = 1\n")
    log = corpus / "docs/history/change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Change log\n\n")
    commit(corpus, "base", "2026-03-01")
    audit = corpus / "docs/records/audits/u-1.md"
    audit.parent.mkdir(parents=True)
    audit.write_text("# U-1\n\n<!-- lookup:auto:start -->\n```\nsrc/guard.py: none\n```\n\n| rule | applied how |\n"
                     "|---|---|\n| `utc-timestamps` | stored the time in UTC |\n| `migration-has-a-rollback` |  |\n"
                     "<!-- lookup:auto:end -->\n")
    log.write_text("# Change log\n\n- **2026-03-05** First\n  **Trigger:** [cause:incident pattern:guard-matches-the-call "
                   "files:src/guard.py audit:docs/records/audits/u-1.md] x\n\n")
    (corpus / "src/guard.py").write_text("x = 2\n")
    commit(corpus, "one", "2026-03-05")
    needs = {r["slug"] for r in memory.replay(*load(corpus))["rows"]}
    assert needs == {"guard-matches-the-call", "utc-timestamps"}          # an unanswered row is not a need


# ------------------------------------------- nothing kept only where it can be purged

def _six(root, cfg, home):
    return memory.outside_the_repository(root, cfg, home)


def test_an_agent_left_at_its_default_retention_fails_the_health_check(corpus, tmp_path):
    root, cfg = load(corpus)
    home = tmp_path / "home"
    home.mkdir()
    assert _six(root, cfg, home).status == "PASS"                       # no agent here deletes its records
    (root / ".claude").mkdir()
    r = _six(root, cfg, home)
    assert r.status == "FAIL" and "deletes session transcripts after 30 days by default" in r.lines[0]
    (root / ".claude/settings.json").write_text('{"cleanupPeriodDays": 30}')
    r = _six(root, cfg, home)
    assert r.status == "FAIL" and "sets cleanupPeriodDays to 30" in r.lines[0]
    (root / ".claude/settings.json").write_text('{"cleanupPeriodDays": 36500}')
    r = _six(root, cfg, home)
    assert r.status == "PASS" and "session transcripts are kept 36500 days (settings.json)" in r.lines[0]
    assert "was not measured" in r.lines[-1]                            # no agent folder for this project


def test_the_users_own_setting_counts_and_a_project_setting_overrides_it(corpus, tmp_path):
    root, cfg = load(corpus)
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (root / ".claude").mkdir()
    (home / ".claude/settings.json").write_text('{"cleanupPeriodDays": 99999}')
    assert _six(root, cfg, home).status == "PASS"
    (root / ".claude/settings.local.json").write_text('{"cleanupPeriodDays": 7}')
    assert _six(root, cfg, home).status == "FAIL"


def test_agent_memory_outside_the_repository_is_reported_with_where_it_is(corpus, tmp_path):
    root, cfg = load(corpus)
    home = tmp_path / "home"
    (root / ".claude").mkdir()
    (root / ".claude/settings.json").write_text('{"cleanupPeriodDays": 36500}')
    mem = memory._claude_project_dir(root, home) / "memory"
    mem.mkdir(parents=True)
    r = _six(root, cfg, home)
    assert r.status == "PASS" and "keeps no memory of its own" in r.lines[-1]
    (mem / "MEMORY.md").write_text("- prefers tabs\n")
    r = _six(root, cfg, home)
    assert r.status == "WARN" and "1 file(s) of agent memory are kept outside the repository" in r.lines[-1]
    assert "rig harvest lists them" in r.lines[-1] and "rig harvest --delete" in r.lines[-1]
