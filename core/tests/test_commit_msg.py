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
    assert judge(signing, monkeypatch, f"Fix\n\nSigned-off-by: {WHO}\n") == 0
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
