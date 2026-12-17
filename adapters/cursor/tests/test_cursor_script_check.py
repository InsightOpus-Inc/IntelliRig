# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-27 row A15: the script check through the Cursor guard, answered in Cursor's own form.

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
    import cursor_guard
    monkeypatch.setattr(cursor_guard.rig_guard.tempfile, "gettempdir", lambda: str(tmp_path / "temp"))
    yield cursor_guard
    fence.alive(canary)


def shell(guard, command, project, conversation="c1"):
    return guard.evaluate({"hook_event_name": "beforeShellExecution", "command": command, "cwd": str(project),
                           "conversation_id": conversation})


def test_a15_a_first_tier_script_is_refused(guard, project, tmp_path):
    rows = [f'HELP_DIR="{absent(tmp_path)}"', f'IMG_DIR="{absent(tmp_path)}/img"', "for name in one two; do",
            '  rm -rf "$HELP_DIR/$IMG_DIR/$name"', "done"]
    write_script(project, "x.sh", rows)
    for command in ("./x.sh", "bash x.sh"):
        out = shell(guard, command, project)
        assert out["permission"] == "deny" and out["user_message"] == out["agent_message"], (command, out)
        assert f"[{RULE}]" in out["user_message"] and "SC2115" in out["user_message"]
    assert shell(guard, "ls -la", project) == {"permission": "allow"}


def test_a15_fix_then_a_person_is_cursors_own_question(guard, project, tmp_path):
    write_script(project, "quote.sh", [f'f="{absent(tmp_path)}/one file"', "rm -f $f"])
    first = shell(guard, "./quote.sh", project, conversation="a15")
    assert first["permission"] == "deny" and "SC2086" in first["user_message"] and "(tier 2)" in first["user_message"]
    again = shell(guard, "./quote.sh", project, conversation="a15")
    assert again["permission"] == "ask" and "SC2086" in again["user_message"], again
    assert shell(guard, "./quote.sh", project, conversation="another")["permission"] == "deny"


def test_a15_powershell_code_a_shell_call_starts_is_refused(guard, project):
    command = "powershell -NoProfile -Command 'Remove-Item \"$a\\$b\" -Recurse -Force'"
    out = shell(guard, command, project)
    assert out["permission"] == "deny" and "PS-PATH" in out["user_message"] and f"[{RULE}]" in out["user_message"], out
    fixed = "powershell -NoProfile -Command 'Remove-Item \"$a\\out\" -Recurse -Force'"
    assert shell(guard, fixed, project) == {"permission": "allow"}
