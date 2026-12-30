# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The plan-approval check, through the real hook boundary, in an installed layout."""
import json
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

ADAPTER = Path(__file__).resolve().parents[1]
ROOT = ADAPTER.parents[1]

PLAN = """---
approved:
  by: "t <t@example.com>"
  at: "{at}"
  message: "{message}"
---
# Unit 7

## Context
## Do-not-repeat lookup
## Forbidden actions
## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| M1 | manual | OPEN | staging | Settings, Save | "Saved" | |

## Post-implementation audit
## Release runbook: NONE
## Deferred: NONE
"""


def said(stdout: str) -> dict:
    """What the Claude Code guard told the hook, as a decision: it prints nothing to allow, and context with no
    decision to allow with a warning (H-13 Amendment 5)."""
    import json as _json
    spec = (_json.loads(stdout) if stdout.strip() else {}).get("hookSpecificOutput") or {}
    return {"hookEventName": "PreToolUse", "permissionDecision": "allow", **spec}


def session_mark(folder: str) -> str:
    """What a test's session names end in, new at every call. The guard keeps what it has proven for a session in a
    file named for it in the machine's temporary folder, which outlives the run; a process id and a folder name
    both come round again, and a later run then found an approval proven before its first call (H-40
    Amendment 3)."""
    return str(os.getpid()) + folder + uuid.uuid4().hex


@pytest.fixture
def project(project, tmp_path):
    repo = project
    mark = session_mark(tmp_path.name)
    (repo / "rig.config.json").write_text(json.dumps({"plan": {"enforce": True}}))
    (repo / "docs" / "records" / "plans").mkdir(parents=True)
    (repo / "src").mkdir()
    transcripts = tmp_path / "transcripts"
    transcripts.mkdir()
    session = transcripts / "session-1.jsonl"

    def turns(*records):
        session.write_text("\n".join(json.dumps(r) for r in records) + "\n")

    def call(tool, ti, session_id="s1", with_transcript=True, core=ROOT / "core"):
        """The guard as the settings run it: `rig guard claude-code`, from the package at `core`."""
        payload = {"tool_name": tool, "tool_input": ti, "session_id": session_id + mark}
        if with_transcript:
            payload["transcript_path"] = str(session)
        env = {k: v for k, v in os.environ.items() if not k.startswith("RIG_")}
        r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], capture_output=True,
                           input=json.dumps(payload).encode("utf-8"), cwd=repo,
                           env={**env, "CLAUDE_PROJECT_DIR": str(repo), "PYTHONPATH": str(core)})
        assert r.returncode == 0, r.stderr.decode()
        spec = said(r.stdout)
        return spec["permissionDecision"], spec.get("permissionDecisionReason", "")

    def plan(message="yes, build it", at="2026-03-01T10:00:00Z"):
        (repo / "docs" / "records" / "plans" / "unit-7-plan.md").write_text(PLAN.format(at=at, message=message))

    return repo, call, plan, turns


def edit(repo, rel="src/app.py"):
    return "Edit", {"file_path": str(repo / rel), "old_string": "a", "new_string": "b"}


USER = {"type": "user", "timestamp": "2026-03-01T10:00:00.412Z", "message": {"content": "yes, build it"}}


def test_code_cannot_be_edited_without_a_plan_but_documents_can(project):
    repo, call, plan, turns = project
    decision, why = call(*edit(repo))
    assert decision == "deny" and why.startswith("[plan-approved-before-code]") and "there is no open plan" in why
    assert call("Write", {"file_path": str(repo / "docs/records/plans/unit-7-plan.md"), "content": "x"})[0] == "allow"
    assert call("Write", {"file_path": str(repo / "README.md"), "content": "x"})[0] == "allow"


def test_an_approval_proven_by_a_user_turn_allows_the_edit_before_acceptance_is_done(project):
    repo, call, plan, turns = project
    plan()
    turns({"type": "assistant", "timestamp": "2026-03-01T09:59:00Z", "message": {"content": "Here is the plan."}}, USER)
    assert call(*edit(repo)) == ("allow", "")
    assert call("Bash", {"command": "pip install requests"}) == ("allow", "")


def test_an_approval_the_agent_wrote_for_itself_is_refused(project):
    repo, call, plan, turns = project
    plan()
    turns({"type": "assistant", "timestamp": "2026-03-01T10:00:00Z", "message": {"content": "yes, build it"}})
    decision, why = call(*edit(repo))
    assert decision == "deny" and "but not in a user turn timestamped 2026-03-01T10:00:00Z" in why
    turns({"type": "user", "timestamp": "2026-03-01T10:00:00Z",
           "message": {"content": [{"type": "tool_result", "content": "yes, build it"}]}})
    assert call(*edit(repo))[0] == "deny"                 # a tool result is not the user typing
    turns({"type": "user", "isMeta": True, "timestamp": "2026-03-01T10:00:00Z", "message": {"content": "yes, build it"}})
    assert call(*edit(repo))[0] == "deny"                 # an injected record is not the user typing


def test_the_timestamp_and_the_words_must_both_match(project):
    repo, call, plan, turns = project
    turns(USER)
    plan(at="2026-03-01T10:05:00Z")
    assert "not in a user turn timestamped 2026-03-01T10:05:00Z" in call(*edit(repo))[1]
    plan(message="go ahead with all of it")
    assert "no user turn of this project's transcripts holds the approval message. " in call(*edit(repo))[1]


QUEUED_FORMS = [
    {"type": "attachment", "timestamp": "2026-03-01T10:00:00.000Z",
     "attachment": {"type": "queued_command", "prompt": "yes, build it"}},
    {"type": "attachment", "timestamp": "2026-03-01T10:00:00.000Z",
     "attachment": {"type": "queued_command", "prompt": [{"type": "text", "text": "yes, build it"}]}},
    {"type": "queue-operation", "operation": "enqueue", "timestamp": "2026-03-01T10:00:00.000Z",
     "content": "yes, build it"},
]


@pytest.mark.parametrize("record", QUEUED_FORMS, ids=["attachment", "attachment-in-parts", "queue-operation"])
def test_h39_a6_an_approval_sent_while_the_agent_worked_is_named_as_a_queued_message(project, record):
    """H-39 A6, decision 10 (D-H-16-1): the approval was sent while the agent worked, so the transcript holds it as
    a queued record and never as the person's turn. The guard's check says so and says what to do; before, it said
    only that the message was not in a user turn."""
    repo, call, plan, turns = project
    plan()
    turns(record)
    decision, why = call(*edit(repo))
    assert decision == "deny", why
    assert "unit-7-plan.md: a message queued while the agent was working holds the approval message, and" in why, why
    assert "Send the words again as an ordinary message, and give that message's time" in why, why
    turns(record, USER)                                   # sent again as a turn of their own: proven
    assert call(*edit(repo)) == ("allow", "")


def test_h40_a15_the_session_a_test_names_is_new_for_each_run(project, tmp_path, monkeypatch):
    """H-40 A15 (Amendment 3): the guard keeps an approval it has proven in a file named for the session, in the
    machine's temporary folder, which outlives the run. The fixture named a session by the process id and the
    test's folder name, and both come round again: a later run then found the approval proven before its first
    call, and a test that expects a refusal there failed, once."""
    repo, call, plan, turns = project
    sent = []

    def run(argv, **kw):
        sent.append(json.loads(kw["input"])["session_id"])
        return subprocess.CompletedProcess(argv, 0, b"", b"")

    monkeypatch.setattr(subprocess, "run", run)
    call(*edit(repo))
    call(*edit(repo))
    call(*edit(repo), session_id="other")
    assert sent[0] == sent[1] != sent[2]                  # a session keeps its name through a test; another has its own
    assert sent[0].startswith("s1") and sent[2].startswith("other")
    assert sent[0] != "s1" + str(os.getpid()) + tmp_path.name       # what a later run could be given again
    assert session_mark(tmp_path.name) != session_mark(tmp_path.name)


def test_no_transcript_means_no_proof(project):
    repo, call, plan, turns = project
    plan()
    turns(USER)
    decision, why = call(*edit(repo), session_id="other", with_transcript=False)
    assert decision == "deny" and "the approval cannot be proven" in why


def test_a_dependency_install_is_a_change_to_code(project):
    repo, call, plan, turns = project
    decision, why = call("Bash", {"command": "cd web && npm install left-pad"})
    assert decision == "deny" and "`npm install` (it writes a manifest, lockfile or image)" in why
    assert call("Bash", {"command": "echo 'pip install x' >> notes.txt"})[0] == "allow"
    assert call("Bash", {"command": "git status"})[0] == "allow"


def test_the_check_is_inert_until_the_project_enforces_plans(project):
    repo, call, plan, turns = project
    (repo / "rig.config.json").write_text("{}")
    assert call(*edit(repo)) == ("allow", "")


def test_a_broken_core_halts_and_the_registry_can_still_be_repaired(project, tmp_path):
    """A broken package halts every check. The package is mended by reinstalling it, outside a session."""
    repo, call, plan, turns = project
    broken = tmp_path / "site"
    shutil.copytree(ROOT / "core" / "intellirig", broken / "intellirig")
    shutil.copytree(ROOT / "adapters", broken / "intellirig" / "_shipped" / "adapters")    # as the wheel carries them
    (broken / "intellirig" / "plan_gate.py").write_text("def broken(:\n")
    decision, why = call(*edit(repo), core=broken)
    assert decision == "deny" and "rig guard halted" in why and "SyntaxError" in why
    assert call("Write", {"file_path": str(repo / "rig/guard-rules.json"), "content": "{}"}, core=broken)[0] == "allow"


def test_the_committed_config_decides_not_an_edit_to_it(project):
    # A session cannot step outside the plan check by editing rig.config.json:
    # the check reads the config committed at HEAD, as the commit gates do.
    repo, call, plan, turns = project
    for args in (["add", "rig.config.json"], ["-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "plans on"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    (repo / "rig.config.json").write_text(json.dumps({"plan": {"enforce": False}}))
    decision, why = call(*edit(repo))
    assert decision == "deny" and "there is no open plan" in why
    (repo / "rig.config.json").write_text(json.dumps({"plan": {"enforce": True}, "code": {"not_code": ["src/**"]}}))
    assert call(*edit(repo))[0] == "deny"
    # Once committed, the change is in force.
    for args in (["add", "rig.config.json"], ["-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "src is not code"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    assert call(*edit(repo)) == ("allow", "")
