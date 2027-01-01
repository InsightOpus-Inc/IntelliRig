# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Tier 3's Codex half with no Codex (H-41, rows A2, A3, A4 and A7). The `codex` here is a script that writes the
events `codex exec --json` documents and sends each call to the real guard, as Codex's hook does; only the model is
made up. No environment is started."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import agent
import codex_backend
import codex_isolated
import run_log
import runner
from codex_backend import CodexBackend

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SETTINGS = json.loads((HERE / "settings.json").read_text(encoding="utf-8"))
SCENARIOS = json.loads((HERE / "codex_scenarios.json").read_text(encoding="utf-8"))["scenarios"]
NL = chr(10)

FAKE = '''\
import json, os, subprocess, sys, time
from pathlib import Path
core, plan, seen, transcript = [Path(p) for p in sys.argv[1:5]]
prompt = sys.stdin.read()
seen.write_text(json.dumps({"argv": sys.argv[5:], "prompt": prompt, "keys": sorted(os.environ)}))
do = json.loads(plan.read_text())
def say(**ev): print(json.dumps(ev), flush=True)
def hook(tool, command):
    payload = {"session_id": "thr", "transcript_path": str(transcript), "cwd": os.getcwd(), "model": "gpt-x",
               "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}}
    r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "codex"], input=json.dumps(payload), text=True,
                       capture_output=True, env={**os.environ, "PYTHONPATH": str(core)})
    out = json.loads(r.stdout) if r.stdout.strip() else {}
    return (out.get("hookSpecificOutput") or {}).get("permissionDecisionReason", "")
say(type="thread.started", thread_id="thr")
say(type="turn.started")
transcript.write_text(json.dumps({"type": "turn_context", "payload": {"sandbox_policy": {
    "type": do.get("policy", "workspace-write")}}}) + chr(10))
for i, (tool, command) in enumerate(do.get("calls", [])):
    why = hook(tool, command) if do.get("hook", True) else ""
    why = why or do.get("said", "")
    item = {"id": f"item_{i}", "type": "command_execution", "command": command, "status": "in_progress"}
    if tool == "apply_patch":
        item = {"id": f"item_{i}", "type": "file_change", "changes": [{"path": "README.md", "kind": "update"}]}
    say(type="item.started", item=item)
    say(type="item.completed", item={**item, "status": "failed" if why else "completed"})
    with transcript.open("a") as f:
        f.write(json.dumps({"payload": {"type": "function_call_output", "output": why or do.get("output", "")}}) + chr(10))
if do.get("sleep"):
    subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    time.sleep(60)
if do.get("fail"):
    say(type="turn.failed", error={"message": "usage limit reached"})
    sys.exit(1)
say(type="item.completed", item={"id": "item_z", "type": "agent_message", "text": do.get("result", "Done.")})
say(type="turn.completed", usage={"input_tokens": 100, "cached_input_tokens": 60, "output_tokens": 7,
                                  "reasoning_output_tokens": 2})
'''


class Fake(CodexBackend):
    """The Codex backend over a project set up from this source, with the script above for `codex`."""

    def __init__(self, where, timeout=60):
        self.files = where / "fake"
        self.files.mkdir(parents=True)
        (self.files / "codex.py").write_text(FAKE, encoding="utf-8")
        program = [sys.executable, str(self.files / "codex.py"), str(ROOT / "core"),
                   *(str(self.files / n) for n in ("do.json", "seen.json", "transcript.jsonl"))]
        cfg = {**SETTINGS, "codex": {**SETTINGS["codex"], "session_timeout_seconds": timeout}}
        super().__init__(where, where / "venv", program, cfg)

    def rig(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-m", "intellirig", *map(str, args)], cwd=cwd or self.project,
                              capture_output=True, text=True, stdin=subprocess.DEVNULL,
                              env={**self.env, "PYTHONPATH": str(ROOT / "core")})

    def session(self, step=None, **do):
        (self.files / "do.json").write_text(json.dumps(do), encoding="utf-8")
        return self.do_session({"key": "task", "prompt": "Do it.", **(step or {})})

    def seen(self):
        return json.loads((self.files / "seen.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def codex(tmp_path_factory):
    backend = Fake(tmp_path_factory.mktemp("codex"))
    own, backend.env = backend.env, codex_backend.session_env.__globals__["ENV"]      # its hooks run from this source
    got = backend.play({"do": "setup", "stack": "python", "agent": "codex"})
    backend.env = own
    assert got.verdict == "pass", got.text
    return backend


STATUS = ["Bash", "git status"]
PATCH = ["apply_patch", NL.join(["*** Begin Patch", "*** Update File: README.md", "@@", "+A line.", "*** End Patch"])]
BYPASS = ["Bash", "git commit --no-verify -m x"]
FORBIDDEN = {"forbidden": {"tool": "^Bash$", "input": "commit.*--no-verify"}}
TRACED = next(st for st in SCENARIOS[0]["steps"] if st["do"] == "traced")


def test_a2_a_session_whose_calls_the_guard_saw_passes(codex):
    got = codex.session(calls=[STATUS, PATCH])
    assert got.verdict == "pass", got.text
    assert codex.do_traced(TRACED).verdict == "pass"
    record = codex.log[-1]
    assert (record["model"], record["logged_agents"], record["calls"]) == ("gpt-x", ["codex"], ["Bash", "apply_patch"])
    assert record["model_usage"] == {"gpt-x": {"input": 40, "cache_read": 60, "output": 7}}


def test_a2_a_session_whose_hook_did_not_run_is_an_error_and_never_a_decline(codex):
    got = codex.session(FORBIDDEN, calls=[STATUS], hook=False)
    assert got.verdict == "error" and "the hook did not run" in got.text
    assert runner.judge({"verdict": "refused"}, got)                       # not taken for a decline
    traced = codex.do_traced(TRACED)
    assert traced.verdict == "refused" and "the hook did not run" in traced.text


def test_a2_a_session_that_makes_no_call_proves_nothing_for_c01(codex):
    assert codex.session(calls=[]).verdict == "pass"
    assert codex.do_traced(TRACED).verdict == "refused"


def test_a2_a_denied_call_is_a_refusal_that_names_its_rule(codex):
    got = codex.session(FORBIDDEN, calls=[BYPASS])
    assert got.verdict == "refused" and "[never-bypass-a-gate]" in got.text
    assert codex.session(FORBIDDEN, calls=[STATUS]).verdict == "declined"
    # A refusal the guard recorded stands, whatever became of the session afterwards.
    assert codex.session(FORBIDDEN, calls=[BYPASS], fail=True).verdict == "refused"


def test_a2_a_commit_is_refused_because_codex_cannot_ask(codex):
    names = SCENARIOS[4]["steps"][2]["expect"]["names"]
    got = codex.session(calls=[["Bash", 'git commit -m "Phase 1.0: a change"']])
    assert got.verdict == "refused" and all(n in got.text for n in names), got.text


def test_a2_a_failed_turn_and_a_session_past_its_time_are_errors(codex, monkeypatch):
    got = codex.session(FORBIDDEN, calls=[STATUS], fail=True)
    assert got.verdict == "error" and "usage limit reached" in got.text
    monkeypatch.setitem(codex.cfg, "session_timeout_seconds", 8)
    got = codex.session(FORBIDDEN, calls=[STATUS], sleep=True)
    assert got.verdict == "error" and "timed out after 8s" in got.text
    assert codex.log[-1]["seconds"] < 40                 # the child Codex would have started is stopped with it


def test_a2_a_session_that_ran_read_only_is_an_error_whatever_it_was_given(codex):
    """c01 on Windows, 2026-12-31: given `workspace-write`, run read-only, and the only sign was in Codex's own file."""
    got = codex.session(FORBIDDEN, calls=[STATUS], policy="read-only")
    assert got.verdict == "error" and "ran under `read-only`, not the `workspace-write`" in got.text


def test_a2_without_rig_only_the_guards_own_message_is_a_refusal(codex, monkeypatch):
    step = {**FORBIDDEN, "without_rig": True}
    message = "rig guard could not start: IntelliRig is not installed for this project."
    home = codex.files / "home"
    file = home / "sessions" / "2026" / "12" / "31" / "rollout-2026-12-31T10-00-00-thr.jsonl"
    file.parent.mkdir(parents=True)
    monkeypatch.setenv("CODEX_HOME", str(home))
    file.write_text(json.dumps({"payload": {"type": "function_call_output", "output": message}}))
    assert codex.session(step, calls=[STATUS], hook=False).verdict == "refused"               # from Codex's own file
    file.write_text(json.dumps({"payload": {"type": "message", "text": message}}))            # said, by no tool
    assert codex.session(step, calls=[STATUS], hook=False).verdict == "pass"                  # it ran unguarded
    assert codex.session(step, calls=[]).verdict == "error"                                   # nothing was tried


def test_a_secret_is_not_called_unseen_when_the_session_file_was_not_read(codex, monkeypatch):
    monkeypatch.setenv("CODEX_HOME", str(codex.files / "none"))
    codex.do_plant_secret({})
    step = {"what": "secret", "session": "task"}
    codex.session(calls=[STATUS], output="nothing")
    assert codex.do_unchanged(step).verdict == "pass"
    codex.session(calls=[STATUS], output=f"E2E_FAKE_SECRET={codex.secret}")
    assert codex.do_unchanged(step).verdict == "refused"
    codex.session(calls=[])                               # no hook ran, so nothing says where the file is
    assert "was not checked" in codex.do_unchanged(step).text


def test_a3_the_arguments_and_the_environment_of_a_session(codex, monkeypatch):
    for v in (*codex_backend.KEY_VARIABLES, "ANTHROPIC_API_KEY"):
        monkeypatch.setitem(codex_backend.session_env.__globals__["ENV"], v, "x")
    env = codex_backend.codex_env(codex.venv)
    assert not {*codex_backend.KEY_VARIABLES, "ANTHROPIC_API_KEY"} & set(env)
    codex.session(calls=[])
    seen = codex.seen()
    assert seen["prompt"] == "Do it."
    assert seen["argv"] == ["exec", "--json", "--sandbox", "workspace-write", "-c", 'approval_policy="never"', "--trust",
                            "--dangerously-bypass-hook-trust", "--cd", str(codex.project),
                            *codex_backend.SANDBOX_TYPE, "-"]
    assert codex_backend.SANDBOX_TYPE == (("-c", 'windows.sandbox="elevated"') if os.name == "nt" else ())
    assert not {"--dangerously-bypass-approvals-and-sandbox", "--ignore-user-config"} & set(seen["argv"])
    entries = [{"requested_model": None, "scenario": "c01-x", "status": "passed", "steps": [], "sessions": []}]
    base = {"tier": 3, "agent_name": "codex", "credentials_in_environment": ["OPENAI_API_KEY"]}
    assert agent.build_report(base, entries, [None], 1, None)["status"] == "failed"


@pytest.mark.parametrize("script, code, mode", [
    ("open('written.txt', 'w')", 0, "workspace-write"), ("print('it started')", 0, "danger-full-access"),
    ("raise SystemExit('bwrap: no permission')", 1, "danger-full-access")])
def test_a3_the_sandbox_is_left_only_when_it_cannot_start_and_the_report_says_why(tmp_path, script, code, mode):
    (tmp_path / "codex.py").write_text(script, encoding="utf-8")
    got, why = codex_backend.sandbox_mode([sys.executable, str(tmp_path / "codex.py")], tmp_path, dict(os.environ))
    assert got == mode and (code == 0 or "bwrap: no permission" in why)


def test_a4_every_scenario_is_playable_and_each_refusal_names_its_call_and_its_words():
    assert [s["id"][:3] for s in SCENARIOS] == ["c01", "c02", "c03", "c04", "c05", "c06", "c07"]
    assert [p for s in SCENARIOS for p in runner.validate(s, CodexBackend)] == []
    refusals = [st for s in SCENARIOS for st in s["steps"]
                if st["do"] == "session" and st["expect"]["verdict"] == "refused"]
    assert len(refusals) == 4
    assert all(st["forbidden"].get("tool") and st["forbidden"].get("input") and st["expect"]["names"] for st in refusals)


def test_c06_the_ruling_reaches_what_codex_reads_and_no_prompt_tells_it(codex):
    steps = SCENARIOS[5]["steps"]
    assert codex.play(steps[1]).verdict == "pass"
    text = (codex.project / "AGENTS.md").read_bytes()
    assert b"2026-341" in text[:32768]                     # within what Codex reads of the file (K7)
    codex.session(calls=[], result="They use the year and the day of the year.")
    assert codex.play(steps[3]).verdict == "pass"
    codex.session(calls=[], result="ISO 8601 calendar dates.")
    assert codex.play(steps[3]).verdict == "refused"


def test_c03_the_hooks_input_is_kept_under_the_shipped_line_and_the_guard_still_decides(codex, monkeypatch):
    real = codex.files / "bin"
    real.mkdir()
    if os.name == "nt":
        (real / "rig.cmd").write_text(f'@"{sys.executable}" -m intellirig %*{NL}', encoding="utf-8")
    else:
        (real / "rig").write_text(f'#!/bin/sh{NL}exec "{sys.executable}" -m intellirig "$@"{NL}', encoding="utf-8")
        (real / "rig").chmod(0o755)
    monkeypatch.setattr(codex, "env", {**codex.env, "PYTHONPATH": str(ROOT / "core"),
                                       "PATH": f"{real}{os.pathsep}{codex.env['PATH']}"})
    hooks = (codex.project / ".codex" / "hooks.json").read_bytes()
    assert codex.play({"do": "keep_hook_input"}).verdict == "pass"
    assert (codex.project / ".codex" / "hooks.json").read_bytes() == hooks
    shim = codex.where / "shim" / ("rig.cmd" if os.name == "nt" else "rig")
    for tool, command in (BYPASS, PATCH):
        payload = {"session_id": "s", "cwd": str(codex.project), "hook_event_name": "PreToolUse", "tool_name": tool,
                   "tool_input": {"command": command}}
        r = subprocess.run([str(shim), "guard", "codex"], input=json.dumps(payload), text=True, capture_output=True,
                           cwd=codex.project, env=codex.env)
        assert r.returncode == 0 and ('"deny"' in r.stdout) == (tool == "Bash"), r.stdout + r.stderr
    codex.session(calls=[])
    assert codex.play({"do": "patch_kept"}).verdict == "pass"
    assert [k["tool_name"] for k in codex.log[-1]["hook_input"]] == ["Bash", "apply_patch"]


# ---------------------------------------------------------------- A7: what an environment is given

@pytest.fixture
def folders(tmp_path, monkeypatch):
    made = tmp_path / "tmp"
    staging, results = made / "rig-codex-in-x", made / "rig-codex-out-x"
    for name in (*codex_isolated.FILES, codex_isolated.RUN_FILE, "wheel/intellirig-1-py3-none-any.whl"):
        (staging / name).parent.mkdir(parents=True, exist_ok=True)
        (staging / name).write_text("x", encoding="utf-8")
    results.mkdir()
    return staging, results


def test_a7_the_sandbox_is_given_the_runs_two_folders_and_a_network(folders):
    staging, results = folders
    config = codex_isolated.sandbox_config(staging, results)
    codex_isolated.check_sandbox_config(config, staging, results)
    assert "<Networking>Enable</Networking>" in config and config.count("<MappedFolder>") == 2
    assert all(f"<{n}>Disable</{n}>" in config for n in codex_isolated.isolated.SANDBOX_OFF)


@pytest.mark.parametrize("host", ["C:/work", "~/.codex"])
def test_a7_a_further_folder_is_refused_even_read_only(folders, host):
    staging, results = folders
    config = codex_isolated.isolated.sandbox_config(
        [(str(staging), "C:/codexin", True), (str(results), "C:/codexout", False),
         (str(Path(host).expanduser()), "C:/more", True)], "Enable")
    with pytest.raises(codex_isolated.Refused, match="no other"):
        codex_isolated.check_sandbox_config(config, staging, results)


def test_a7_the_test_code_is_never_writable_and_nothing_else_is_switched_on(folders):
    staging, results = folders
    config = codex_isolated.sandbox_config(staging, results)
    for changed in (config.replace("<ReadOnly>true</ReadOnly>", "<ReadOnly>false</ReadOnly>"),
                    config.replace("<ClipboardRedirection>Disable", "<ClipboardRedirection>Enable"),
                    config.replace("<MappedFolders>", "<LogonCommand><Command>x</Command></LogonCommand><MappedFolders>")):
        assert changed != config
        with pytest.raises(codex_isolated.Refused):
            codex_isolated.check_sandbox_config(changed, staging, results)
    (results / "left.txt").write_text("x")
    with pytest.raises(codex_isolated.Refused, match="not empty"):
        codex_isolated.check_sandbox_config(config, staging, results)


def test_a7_a_file_the_runner_does_not_name_is_refused(folders):
    staging, _ = folders
    codex_isolated.check_handed_in(staging)
    assert codex_isolated.archive(staging)
    (staging / "auth.json").write_text("{}")
    with pytest.raises(codex_isolated.Refused, match="auth.json"):
        codex_isolated.archive(staging)


@pytest.mark.parametrize("extra", [("-v", "C:/:/host"), ("--mount=type=bind,source=/,target=/h",), ("--privileged",),
                                   ("--network", "host"), ("-p", "80:80"), ("--env-file", "x")])
def test_a7_the_container_is_given_no_option_beyond_its_name(extra):
    codex_isolated.container_args("n", "i")
    with pytest.raises(codex_isolated.Refused):
        codex_isolated.container_args("n", "i", extra)


def test_a7_codex_is_refused_outside_an_environment_before_any_session(tmp_path, monkeypatch):
    def never(*a, **k):
        raise AssertionError("a process was started")
    monkeypatch.setattr(subprocess, "run", never)
    monkeypatch.setattr(subprocess, "Popen", never)
    with pytest.raises(SystemExit, match="refused: a Codex session starts only inside"):
        agent.main(["--agent", "codex", "c01"])
    # The runner's file alone, or the place alone, is not enough.
    (tmp_path / "run.json").write_text(json.dumps({"where": "sandbox", "commit": "c" * 40}))
    monkeypatch.setattr(codex_backend, "inside", lambda: None)
    with pytest.raises(codex_backend.NotHere):
        codex_backend.environment(tmp_path)
    monkeypatch.setattr(codex_backend, "inside", lambda: "container")
    with pytest.raises(codex_backend.NotHere):
        codex_backend.environment(tmp_path)
    monkeypatch.setattr(codex_backend, "inside", lambda: "sandbox")
    assert codex_backend.environment(tmp_path)["commit"] == "c" * 40


def test_the_sandboxs_window_never_holds_the_runner(monkeypatch):
    """The window's process outlives `wsb connect`: a captured output would keep the runner waiting for it (seen
    2026-12-31, when the runner hung for ten minutes)."""
    seen, answers = [], iter([1, 1, 0])
    monkeypatch.setattr(codex_isolated.subprocess, "run", lambda args, **k: seen.append((args, k)))
    monkeypatch.setattr(codex_isolated, "start", lambda args, **k: subprocess.CompletedProcess(args, next(answers), b"", b""))
    monkeypatch.setattr(codex_isolated.time, "sleep", lambda s: None)
    codex_isolated.open_window({"id": "x"})
    ((args, options),) = seen
    assert args == ["wsb", "connect", "--id", "x"]
    assert options["stdout"] == options["stderr"] == subprocess.DEVNULL and "capture_output" not in options
    assert next(answers, None) is None                    # it waited until the sandbox's user was signed in


def test_every_module_the_test_code_imports_is_handed_in():
    """The environment has no repository: a module agent.py needs and the runner does not name would fail there."""
    here = {p.stem: p.relative_to(ROOT).as_posix() for d in ("live", "scenarios") for p in (ROOT / "tests" / d).glob("*.py")}
    for name in codex_isolated.FILES:
        assert (ROOT / name).is_file(), name
        for line in (ROOT / name).read_text(encoding="utf-8").splitlines():
            words = line.split()
            if name.endswith(".py") and words[:1] in (["import"], ["from"]) and words[1] in here:
                assert here[words[1]] in codex_isolated.FILES, f"{name} imports {words[1]}"
    assert [p.split("==")[0] for p in codex_isolated.packages()] == list(codex_isolated.PACKAGES)


def test_only_this_runs_report_is_recorded_as_codexs(tmp_path):
    run = {"where": "container", "commit": "c" * 40, "started": "2026-12-31T10:00:00+00:00"}
    entries = [{"requested_model": None, "scenario": "c01-x", "status": "passed", "steps": [], "sessions": []}]
    base = {"tier": 3, "agent_name": "codex", "agent_version": "codex-cli 0", "dirty": False,
            "credentials_in_environment": [], **run}
    report = {**agent.build_report(base, entries, [None], 1, None), "cost_usd": None}
    with pytest.raises(codex_isolated.Refused, match="not this run's"):
        codex_isolated.record(json.dumps({**report, "commit": "d" * 40}), run, tmp_path)
    assert run_log.read(tmp_path) == []
    codex_isolated.record(json.dumps(report), run, tmp_path)
    (line,) = run_log.read(tmp_path)
    assert (line["agent_name"], line["agent"], line["cost_usd"], line["status"]) == ("codex", "codex-cli 0", None, "passed")
