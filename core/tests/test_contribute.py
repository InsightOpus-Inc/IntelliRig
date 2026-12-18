# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Offering a local rule upstream: qualify, rewrite to the adopted form, list what may identify the project."""
import json
import subprocess

import pytest

from intellirig import config as rig_config, contribute, rules as rig_rules

RULE = """---
name: retry-needs-a-ceiling
description: "A retry loop states its ceiling, because an unbounded one turns one outage into two"
transfer: craft
origin: induced
enforcement:
  kind: prose
  ref: "prose: reviewed"
  decided: "owner, 2026-03-01"
recall:
  file: ["src/client.py"]
occurrences: [2026-02-01, 2026-02-20]
---
On 2026-02-20 the Acme sync in src/client.py retried forever (see D-sync-3, mail ops@acme.example).
State the ceiling.
"""


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "acme-billing"
    (root / "rig/rules/local").mkdir(parents=True)
    (root / "src").mkdir()
    (root / "src/client.py").write_text("x = 1\n")
    (root / "rig/rules/local/retry-needs-a-ceiling.md").write_text(RULE)
    (root / "rig.config.json").write_text(json.dumps({"contribute": {"private_terms": ["Acme"]}}))
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root, rig_config.load(root)[1]


def rule(root, cfg, slug="retry-needs-a-ceiling"):
    return rig_rules.parse(contribute.find(root, cfg, slug).read_text(), slug)


def test_the_draft_is_a_well_formed_adopted_rule_without_this_projects_record(repo):
    root, cfg = repo
    meta, body = rule(root, cfg)
    text, notes = contribute.draft("retry-needs-a-ceiling", meta, body, cfg, name="retry-states-its-ceiling")
    out, out_body = rig_rules.parse(text)
    assert rig_rules.check("retry-states-its-ceiling", out) == []
    assert out["origin"] == "adopted" and out["name"] == "retry-states-its-ceiling"
    assert "occurrences" not in out and "recall" not in out and "decided" not in out["enforcement"]
    assert out["evidence"].startswith("2 strike(s) in the contributing project.")
    assert out_body == body
    assert any("recall removed" in n for n in notes) and any("enforcement.decided removed" in n for n in notes)


def test_h28_a_refused_strike_stays_with_the_project_as_its_strikes_do(repo):
    """H-28, section F: `refused` names strikes, so a draft that empties `occurrences` drops it too; left in, the
    draft would name a date that is not among its occurrences and fail the format check."""
    root, cfg = repo
    path = root / "rig/rules/local/retry-needs-a-ceiling.md"
    path.write_text(path.read_text().replace("occurrences: [2026-02-01, 2026-02-20]",
                                             "occurrences: [2026-02-01, 2026-02-20]\nrefused: [2026-02-20]"))
    meta, body = rule(root, cfg)
    assert rig_rules.check("retry-needs-a-ceiling", meta) == []
    text, notes = contribute.draft("retry-needs-a-ceiling", meta, body, cfg)
    out, _ = rig_rules.parse(text)
    assert "refused" not in out and "occurrences" not in out
    assert rig_rules.check("retry-needs-a-ceiling", out) == []
    assert out["evidence"].startswith("2 strike(s) in the contributing project.")     # a refused strike is a strike
    assert not any(n.startswith("refused removed") for n in notes)


def test_the_scan_names_each_thing_that_may_identify_the_project(repo):
    root, cfg = repo
    meta, body = rule(root, cfg)
    found = {f["what"] for f in contribute.scan(contribute.draft("r", meta, body, cfg)[0], root, cfg)}
    assert "listed in config contribute.private_terms (Acme)" in found
    assert "an email address" in found
    assert "a deferral or roadmap id from this project" in found
    assert "a path in this repository (src/client.py)" in found
    assert "the evidence line is not written yet" in found
    assert any(w.startswith("a date") for w in found)


@pytest.mark.parametrize("change, reason", [
    ("transfer: craft|transfer: codebase", "Only practice and craft rules can be adopted"),
    ("origin: induced|origin: adopted\nevidence: elsewhere", "it is already shipped"),
    ("occurrences: [2026-02-01, 2026-02-20]|occurrences: []", "it has no recorded strike"),
])
def test_a_rule_that_does_not_qualify_is_refused_with_the_reason(repo, change, reason, monkeypatch, capsys):
    root, cfg = repo
    a, b = change.split("|")
    p = root / "rig/rules/local/retry-needs-a-ceiling.md"
    p.write_text(RULE.replace(a, b))
    monkeypatch.chdir(root)
    assert contribute.main(["retry-needs-a-ceiling"]) == 1
    assert reason in capsys.readouterr().out
    assert not (root / "rig/reports").exists()


def test_the_command_writes_the_draft_and_the_steps_and_changes_nothing_else(repo, monkeypatch, capsys):
    root, _ = repo
    before = (root / "rig/rules/local/retry-needs-a-ceiling.md").read_text()
    monkeypatch.chdir(root)
    assert contribute.main(["retry-needs-a-ceiling"]) == 0
    out = capsys.readouterr().out
    dest = root / "rig/reports/contributions/retry-needs-a-ceiling"
    steps = (dest / "SUBMISSION.md").read_text()
    assert (dest / "retry-needs-a-ceiling.md").is_file()
    assert "`seeds/rules/craft/retry-needs-a-ceiling.md`" in steps and "the remote's owner" not in steps
    assert "this repository's folder name (acme-billing)" not in steps        # the name is not in the rule
    assert "Nothing has been sent. Your own rule is unchanged." in out
    assert (root / "rig/rules/local/retry-needs-a-ceiling.md").read_text() == before
    assert contribute.main(["--list"]) == 0
    assert "can be offered  retry-needs-a-ceiling  (2 strike(s))" in capsys.readouterr().out
