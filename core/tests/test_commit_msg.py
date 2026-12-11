# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The commit-msg gate: a person certifies each commit, and a waiver's words are on the record (Articles 11, 12)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from intellirig import commit_msg

CORE = Path(__file__).resolve().parents[1]      # not from conftest (rule a-test-never-imports-from-conftest)

WHO = "t <t@example.com>"
WORDS = 'Waived-by: t <t@example.com>: "skip M1 for this commit, it needs the next one"'


def judge(repo, monkeypatch, message, waived=False):
    """The gate on `message`, run as the hook runs it, from the repository."""
    monkeypatch.chdir(repo)
    monkeypatch.setenv("RIG_JUDGE_COMMITTED", "0")                 # registered, so the gate's own setting is undone
    if waived:
        monkeypatch.setenv("RIG_ALLOW_UNVERIFIED", "1")
    else:
        monkeypatch.delenv("RIG_ALLOW_UNVERIFIED", raising=False)
    path = repo / "MSG"
    path.write_text(message, encoding="utf-8")
    return commit_msg.main([str(path)])


@pytest.fixture
def signing(repo):
    repo.configure(commit_msg={"sign_off": True, "waiver_words": True})
    (repo / ".gitignore").write_text("rig/reports/\nMSG\n")
    repo.git("add", "-A")
    repo.git("-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "config in force")
    return repo


def test_a_commit_needs_a_sign_off_naming_its_committer(signing, monkeypatch, capsys):
    assert judge(signing, monkeypatch, "Fix the parser\n") == 1
    out = capsys.readouterr().out
    assert "no Signed-off-by line" in out and "git commit -s" in out
    assert judge(signing, monkeypatch, f"Fix the parser\n\nSigned-off-by: {WHO}\n") == 0
    assert judge(signing, monkeypatch, "Fix the parser\n\nSigned-off-by: someone <else@example.com>\n") == 1
    assert "not the committer" in capsys.readouterr().out
    assert judge(signing, monkeypatch, f"Fix\n\n# Signed-off-by: {WHO}\n") == 1     # a comment line git strips is not one


def test_a_waived_commit_carries_the_owners_words(signing, monkeypatch, capsys):
    signed = f"Build A\n\nSigned-off-by: {WHO}\n"
    assert judge(signing, monkeypatch, signed, waived=True) == 1
    assert "Waived-by:" in capsys.readouterr().out
    assert judge(signing, monkeypatch, signed.replace("Signed", WORDS + "\nSigned"), waived=True) == 0
    assert judge(signing, monkeypatch, signed.replace("Signed", "Waived-by: t\nSigned"), waived=True) == 1   # no words
    assert judge(signing, monkeypatch, signed) == 0                                 # nothing waived, nothing owed


def test_both_checks_are_off_until_a_project_turns_them_on(repo, monkeypatch):
    repo.git("add", "-A")
    repo.git("-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "defaults")
    assert judge(repo, monkeypatch, "Fix the parser\n", waived=True) == 0


def test_the_committed_config_decides_and_a_broken_one_refuses(signing, monkeypatch, capsys):
    signing.configure(commit_msg={"sign_off": False})                               # an edit, not committed
    assert judge(signing, monkeypatch, "Fix\n") == 1
    (signing / "rig.config.json").write_text("{broken")
    signing.git("add", "-A")
    signing.git("-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "broken")
    signing.configure(commit_msg={"sign_off": False})                              # the repair, not yet committed
    assert judge(signing, monkeypatch, "Fix\n") == 1                                  # judged with every switch on
    assert "every switch on" in capsys.readouterr().out
    assert judge(signing, monkeypatch, f"Fix\n\nSigned-off-by: {WHO}\n") == 1       # the unit check is one of them
    assert judge(signing, monkeypatch, f"H-1: Fix\n\nSigned-off-by: {WHO}\n") == 0
    (signing / "rig.config.json").unlink()
    signing.git("add", "-A")
    signing.git("-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "gone")
    monkeypatch.chdir(signing)
    (signing / "rig.config.json").write_text("{broken")
    assert judge(signing, monkeypatch, f"Fix\n\nSigned-off-by: {WHO}\n") == 1       # nothing readable: closed
    assert "commit blocked" in capsys.readouterr().out


def test_the_hook_refuses_a_real_commit_and_records_it(signing, monkeypatch):
    shutil.copy(CORE / "hooks" / "commit-msg", signing / ".githooks" / "commit-msg")
    signing.git("config", "core.hooksPath", ".githooks")
    (signing / "a.txt").write_text("x\n")
    signing.git("add", "a.txt")
    env = {**os.environ, "PYTHONPATH": str(CORE)}
    env.pop("RIG_ALLOW_UNVERIFIED", None)
    r = subprocess.run(["git", "commit", "-q", "-m", "unsigned"], cwd=signing, capture_output=True, text=True, env=env)
    assert r.returncode != 0 and "git commit -s" in r.stdout + r.stderr
    r = subprocess.run(["git", "commit", "-q", "-s", "-m", "signed"], cwd=signing, capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    log = [json.loads(ln) for ln in (signing / "rig/reports/checks.jsonl").read_text().splitlines()]
    assert [x["status"] for x in log if x["check"] == "commit-msg"] == ["fail", "pass"]


@pytest.fixture
def naming(repo):
    repo.configure(commit_msg={"unit": True})
    (repo / ".gitignore").write_text("rig/reports/\nMSG\n")
    repo.git("add", "-A")
    repo.git("-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "H-1: config in force")
    return repo


@pytest.mark.parametrize("message, code", [
    ("Fix the gate\n", 1),
    ("H-17: fix the gate\n", 0),
    ("Phase 1.2: fix\n", 0),
    ("Record the audit of the last unit\n", 1),             # records-only commits name their unit too
    ("Merge branch 'side'\n", 0),
    ('Revert "H-16: fix the gate"\n\nThis reverts commit abc.\n', 0),
    ("H-17 fix the gate\n", 1),                             # the unit then ": ", at the start
    ("Fix H-17: the gate\n", 1),
])
def test_every_commit_names_its_unit_at_the_start_of_its_subject(naming, monkeypatch, capsys, message, code):
    """H-17, A1."""
    monkeypatch.delenv("RIG_NO_UNIT", raising=False)
    assert judge(naming, monkeypatch, message) == code
    if code:
        assert "commit-names-its-work-unit" in capsys.readouterr().out


def test_the_escape_lets_one_commit_through_and_says_so_in_its_message(naming, monkeypatch, capsys):
    monkeypatch.setenv("RIG_NO_UNIT", "1")
    assert judge(naming, monkeypatch, "Fix the gate\n") == 0
    assert "Unit-waived: yes" in trailers(naming)                    # read by git as a trailer, not only present
    assert "Unit-waived: yes" in capsys.readouterr().out
    assert judge(naming, monkeypatch, "H-17: fix the gate\n") == 0            # a named unit needs no escape
    assert "Unit-waived" not in (naming / "MSG").read_text(encoding="utf-8")


def trailers(repo) -> str:
    """The trailers git reads from the message the gate left: only those in its last paragraph."""
    return subprocess.run(["git", "interpret-trailers", "--parse", str(repo / "MSG")], cwd=repo,
                          capture_output=True, text=True, check=True).stdout


def test_a_trailer_the_hooks_add_joins_the_sign_off_and_never_pushes_it_out(naming, monkeypatch):
    """H-20 audit: the waiver and the checkpoint used to be appended as paragraphs of their own, which left
    `Signed-off-by` (written by `git commit -s` before the hook runs) out of the block git reads trailers from."""
    monkeypatch.setenv("RIG_NO_UNIT", "1")
    assert judge(naming, monkeypatch, f"Fix the gate\n\nSigned-off-by: {WHO}\n") == 0
    found = trailers(naming)
    assert f"Signed-off-by: {WHO}" in found and "Unit-waived: yes" in found
    assert "Rig-Tested: no (checkpoint)" in found                     # no release run passed over this change


def test_a_commit_under_way_in_a_merge_is_exempt(naming, monkeypatch):
    monkeypatch.delenv("RIG_NO_UNIT", raising=False)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=naming, capture_output=True, text=True,
                          check=True).stdout.strip()
    (naming / ".git" / "MERGE_HEAD").write_text(head + "\n")
    assert judge(naming, monkeypatch, "Join the side branch\n") == 0


# ------------------------------------------------- H-18, decision 9: an annotation in the message is a record

STRUCK = """---
name: keeps-striking
description: "d"
transfer: practice
origin: induced
enforcement: {{kind: prose, ref: "why"}}
occurrences: [{occ}]
---
body
"""


def _annotated(repo, occ):
    repo.configure(grammar={"adopted": "2026-01-01"})
    (repo / "rig" / "rules" / "keeps-striking.md").write_text(STRUCK.format(occ=occ), encoding="utf-8")
    repo.git("add", "-A")
    root = Path(repo)
    from intellirig import config
    return config.load(repo)[1], root


@pytest.mark.parametrize("annotation,occ,said", [
    ("[cause:typo files:src/a.py]", "", "unknown cause class 'typo'"),
    ("[cause:incident pattern:keeps-striking files:src/a.py]", '"2026-01-02"',
     "strikes pattern:keeps-striking, and rig/rules/keeps-striking.md as staged does not record the strike"),
    ("[cause:incident pattern:keeps-striking files:src/a.py]", '"2026-03-05"', None),
    ("  The commit message says [cause:typo] in passing.", "", None),          # quoted mid-sentence: prose
])
def test_a_standalone_annotation_in_the_message_is_linted(repo, annotation, occ, said):
    """A13."""
    cfg, root = _annotated(repo, occ)
    message = f"H-18: a change\n\n{annotation}\n"
    found = commit_msg.annotation_problems(message, root, cfg, ("2026-03-05",))
    if said is None:
        assert found == []
    else:
        assert any(said in f for f in found), found
