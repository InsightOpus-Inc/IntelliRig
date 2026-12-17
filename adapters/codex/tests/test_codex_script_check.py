# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-27 row A15: the script check through the Codex guard, answered in the form Codex accepts.

Every test here judges text; none starts a script. The process starter is fenced, each test keeps a canary, and a
fixture with a deleting command is inert (tests/isolated/fence.py). Under H-27's decision 29 this module passes in
a throwaway container and in Windows Sandbox before its first run on a developer's machine.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tests" / "isolated")]

import fence                                              # noqa: E402
from fence import absent, write_script                    # noqa: E402

RULE = "a-script-is-checked-before-it-runs"


@pytest.fixture
def guard(monkeypatch, tmp_path):
    started, canary = fence.install(monkeypatch, tmp_path)
    import codex_guard
    monkeypatch.setattr(codex_guard.rig_guard.tempfile, "gettempdir", lambda: str(tmp_path / "temp"))
    yield codex_guard
    fence.alive(canary)


def call(guard, command, repo, session="s1"):
    out = guard.evaluate({"session_id": session, "cwd": str(repo), "hook_event_name": "PreToolUse",
                          "tool_name": "Bash", "tool_input": {"command": command}})
    return (out or {}).get("hookSpecificOutput", {})


def test_a15_a_first_tier_script_is_refused(guard, project, tmp_path):
    rows = [f'HELP_DIR="{absent(tmp_path)}"', f'IMG_DIR="{absent(tmp_path)}/img"', "for name in one two; do",
            '  rm -rf "$HELP_DIR/$IMG_DIR/$name"', "done"]
    write_script(project, "x.sh", rows)
    for command in ("./x.sh", ["bash", "x.sh"]):
        out = call(guard, command, project)
        assert out.get("permissionDecision") == "deny", (command, out)
        assert f"[{RULE}]" in out["permissionDecisionReason"] and "SC2115" in out["permissionDecisionReason"]
    assert call(guard, "ls -la", project) == {}             # an allowed call prints nothing


def test_a15_fix_then_a_person_is_a_refusal_in_words(guard, project, tmp_path):
    write_script(project, "quote.sh", [f'f="{absent(tmp_path)}/one file"', "rm -f $f"])
    first = call(guard, "./quote.sh", project, session="a15")
    assert first.get("permissionDecision") == "deny"
    assert "SC2086" in first["permissionDecisionReason"] and "(tier 2)" in first["permissionDecisionReason"]
    again = call(guard, "./quote.sh", project, session="a15")
    # Codex has no ask and lets an unsupported answer run, so the second time is a refusal that says how a person
    # decides it.
    assert again.get("permissionDecision") == "deny"
    assert again["permissionDecisionReason"].startswith(guard.ASK_IN_WORDS) and "SC2086" in again["permissionDecisionReason"]


def test_a15_powershell_code_a_shell_call_starts_is_refused(guard, project):
    command = "powershell -NoProfile -Command 'Remove-Item \"$a\\$b\" -Recurse -Force'"
    out = call(guard, command, project)
    assert out.get("permissionDecision") == "deny", out
    assert "PS-PATH" in out["permissionDecisionReason"] and f"[{RULE}]" in out["permissionDecisionReason"]
    fixed = "powershell -NoProfile -Command 'Remove-Item \"$a\\out\" -Recurse -Force'"
    assert call(guard, fixed, project) == {}
