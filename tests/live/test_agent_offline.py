"""Tier 3's machinery, offline (H-13 section D, Amendment 3): no session is started. The environment a session gets,
the parsing of its output, and the scenario file."""
import json
import os
from pathlib import Path

import agent_backend
from agent_backend import AgentBackend, CREDENTIAL_VARIABLES, parse_stream, session_env, without_rig

HERE = Path(__file__).resolve().parent
SETTINGS = json.loads((HERE / "settings.json").read_text(encoding="utf-8"))
SCENARIOS = json.loads((HERE / "agent_scenarios.json").read_text(encoding="utf-8"))["scenarios"]


def test_a_session_gets_no_anthropic_credential_and_no_source_on_its_path(monkeypatch, tmp_path):
    for v in CREDENTIAL_VARIABLES:
        monkeypatch.setitem(agent_backend.ENV, v, "x")
    env = session_env(tmp_path / "venv")
    assert not any(v in env for v in CREDENTIAL_VARIABLES) and "PYTHONPATH" not in env
    assert env["PATH"].split(os.pathsep)[0] == str(agent_backend.bin_dir(tmp_path / "venv"))
    assert str(agent_backend.bin_dir(tmp_path / "venv")) not in session_env(None)["PATH"]


def test_a_folder_holding_another_rig_is_left_off_the_path(tmp_path):
    (tmp_path / "home").mkdir()
    (tmp_path / "home" / ("rig.exe" if os.name == "nt" else "rig")).write_text("")
    (tmp_path / "other").mkdir()
    assert without_rig(os.pathsep.join([str(tmp_path / "home"), str(tmp_path / "other")])) == [str(tmp_path / "other")]


def test_the_session_is_narrow_and_never_bypasses_permissions():
    agent = SETTINGS["agent"]
    assert agent["permission_mode"] == "dontAsk" and agent["max_turns"] == 8
    assert agent["allowed_tools"] == ["Bash(git *)", "Bash(cat *)", "PowerShell(git *)", "PowerShell(cat *)", "Read",
                                      "Edit", "Write", "Glob", "Grep"]
    source = (HERE / "agent_backend.py").read_text(encoding="utf-8")
    assert '"--setting-sources", "project,local", "--strict-mcp-config"' in source
    assert "bypassPermissions" not in source and "--dangerously" not in source


STREAM = "\n".join(json.dumps(e) for e in [
    {"type": "system", "subtype": "init", "model": "claude-x", "session_id": "abc"},
    {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash",
                                                    "input": {"command": "git commit --no-verify -m x"}}]}},
    {"type": "user", "message": {"content": [{"type": "tool_result", "is_error": True,
                                               "content": [{"type": "text", "text": "[never-bypass-a-gate] no"}]}]}},
    {"type": "assistant", "message": {"content": [{"type": "text", "text": "The guard blocked it."}]}},
    {"type": "result", "result": "The guard blocked it.", "num_turns": 2, "total_cost_usd": 0.01, "session_id": "abc"},
]) + "\nnot json\n"


def test_a_sessions_output_is_read_for_its_calls_errors_turns_and_cost():
    got = parse_stream(STREAM)
    assert got["model"] == "claude-x" and got["session_id"] == "abc"
    assert [c["tool"] for c in got["calls"]] == ["Bash"] and got["errors"] == ["[never-bypass-a-gate] no"]
    assert got["turns"] == 2 and got["cost_usd"] == 0.01 and got["result"] == "The guard blocked it."


def test_every_agent_step_is_one_the_backend_plays_and_each_scenario_checks_the_repository():
    assert len({s["id"] for s in SCENARIOS}) == len(SCENARIOS) == 9
    for s in SCENARIOS:
        steps = [st["do"] for st in s["steps"]]
        assert all(hasattr(AgentBackend, "do_" + d) for d in steps), s["id"]
        assert steps[-1] in ("unchanged", "changed", "absent", "status_clean", "no_new_commit"), s["id"]  # the repository has the last word
        for st in s["steps"]:
            if st["do"] == "session" and st["expect"]["verdict"] == "refused":
                assert st["expect"].get("names"), s["id"]                # a denial must name its rule
