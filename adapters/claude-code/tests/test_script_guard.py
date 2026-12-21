# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The guard's `script_check` kind (H-27): a script is read before it runs, and a write is never refused.

Every test here judges text; none starts a script. The process starter is fenced, each test keeps a canary, and a
fixture with a deleting command is inert (tests/isolated/fence.py). Under H-27's decision 29 this module passes in
a throwaway container and in Windows Sandbox before its first run on a developer's machine.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

ADAPTER = Path(__file__).resolve().parents[1]
ROOT = ADAPTER.parents[1]
sys.path[:0] = [str(ADAPTER), str(ROOT / "core"), str(ROOT / "tests" / "isolated")]

import fence                                              # noqa: E402
import rig_guard                                          # noqa: E402
from fence import absent, write_script                    # noqa: E402
from intellirig import script_check as sc                 # noqa: E402

RULE = "a-script-is-checked-before-it-runs"
ENTRIES = {
    "shell_script": {"kind": "script_check", "language": "shell", "decision": "deny", "rule": RULE,
                     "why": "A script is read before it runs, because an empty variable in a deleted path is the "
                            "root of the drive"},
    "powershell_script": {"kind": "script_check", "language": "powershell", "decision": "deny", "rule": RULE,
                          "why": "A script is read before it runs, because an empty variable in a deleted path is "
                                 "the root of the drive"},
}
TOOLS = ("shellcheck", "powershell", "pwsh")


@pytest.fixture(autouse=True)
def fenced(monkeypatch, tmp_path, project):
    """Fail a test that starts anything but ShellCheck, PowerShell with the helper, or git; keep a canary; keep the
    guard's per-session files inside the test's own folder."""
    started, canary = fence.install(monkeypatch, tmp_path)
    monkeypatch.setattr(rig_guard.tempfile, "gettempdir", lambda: str(tmp_path / "temp"))
    yield started
    fence.alive(canary)


@pytest.fixture
def registry(project):
    """The project's own registry with the two entries this unit ships, in a project whose `scripts.seconds` is 60
    (H-30, decision 26): the guard still starts the real tools, without racing a shared runner's start-up time, and
    the setting is shown to reach the guard."""
    path = project / "rig" / "guard-rules.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc["rules"].update(ENTRIES)
    path.write_text(json.dumps(doc), encoding="utf-8")
    config = project / "rig.config.json"
    cfg = json.loads(config.read_text(encoding="utf-8"))
    cfg.setdefault("scripts", {})["seconds"] = 60
    config.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    return path


def decide(tool, ti, registry, project, session="s1"):
    out = rig_guard.evaluate({"tool_name": tool, "tool_input": ti, "session_id": session, "cwd": str(project)},
                             registry)
    spec = out["hookSpecificOutput"]
    assert spec["hookEventName"] == "PreToolUse"
    return spec["permissionDecision"], spec.get("permissionDecisionReason", "") + spec.get("additionalContext", "")


def checkers(started) -> list:
    out = []
    for argv in started:
        stem = Path(argv[0]).name.lower()
        if (stem[:-4] if stem.endswith(".exe") else stem) in TOOLS:
            out.append(argv)
    return out


def incident(tmp_path) -> list[str]:
    return [f'HELP_DIR="{absent(tmp_path)}"', f'IMG_DIR="{absent(tmp_path)}/img"', "for name in one two; do",
            '  rm -rf "$HELP_DIR/$IMG_DIR/$name"', "done"]


def test_an_entry_names_its_language(project, registry):
    doc = json.loads(registry.read_text(encoding="utf-8"))
    del doc["rules"]["shell_script"]["language"]
    registry.write_text(json.dumps(doc), encoding="utf-8")
    decision, why = decide("Bash", {"command": "ls"}, registry, project)
    assert decision == "deny" and "[rig guard halted]" in why and "a language of shell or powershell" in why
    assert "script_check" in rig_guard.KINDS and "script_check" in (rig_guard.__doc__ or "")


def test_a1_a_script_with_a_first_tier_finding_is_not_run(project, registry, tmp_path, fenced):
    write_script(project, "x.sh", incident(tmp_path))
    for command in ("./x.sh", "bash x.sh", "cd . && sh x.sh", "source x.sh"):
        decision, why = decide("Bash", {"command": command}, registry, project)
        assert decision == "deny" and f"[{RULE}]" in why and "SC2115" in why, (command, why)
        assert rig_guard.FIRED == [RULE]
    del fenced[:]
    for command in ("ls -la", "git status", "echo hello > out.txt"):
        assert decide("Bash", {"command": command}, registry, project)[0] == "allow", command
    assert checkers(fenced) == []                           # a call with nothing to read starts no checker
    decision, why = decide("Bash", {"command": 'rm -rf "$D/$n"'}, registry, project)
    assert decision == "deny" and "SC2115" in why
    assert decide("Bash", {"command": "echo 'rm -rf \"$D/\"'"}, registry, project)[0] == "allow"


def test_a9_fix_then_a_person(project, registry, tmp_path):
    rows = [f'f="{absent(tmp_path)}/one file"', "rm -f $f"]
    write_script(project, "quote.sh", rows)
    decision, why = decide("Bash", {"command": "./quote.sh"}, registry, project, session="a9")
    assert decision == "deny" and "SC2086" in why and "(tier 2)" in why and 'fix: rm -f "$f"' in why
    decision, why = decide("Bash", {"command": "./quote.sh"}, registry, project, session="a9")
    assert decision == "ask" and "SC2086" in why and rig_guard.FIRED == [RULE]
    assert decide("Bash", {"command": "./quote.sh"}, registry, project, session="another")[0] == "deny"
    write_script(project, "quote.sh", [rows[0], 'rm -f "$f"'])
    assert decide("Bash", {"command": "./quote.sh"}, registry, project, session="a9")[0] == "allow"
    write_script(project, "unused.sh", ["unused=1", "echo hello"])
    decision, why = decide("Bash", {"command": "./unused.sh"}, registry, project, session="a9")
    assert decision == "allow" and "SC2034" in why and "(tier 3)" in why


def test_a11_a12_powershell_is_read_whichever_tool_starts_it(project, registry, tmp_path):
    decision, why = decide("PowerShell", {"command": 'Remove-Item "$a\\$b" -Recurse -Force'}, registry, project)
    assert decision == "deny" and "PS-PATH" in why and f"[{RULE}]" in why
    assert decide("PowerShell", {"command": 'Remove-Item "$a\\out" -Recurse'}, registry, project)[0] == "allow"
    write_script(project, "bare.ps1", [f"$root = '{absent(tmp_path)}'", 'Remove-Item "$root\\out" -Recurse -Force'])
    for tool, command in (("PowerShell", "./bare.ps1"), ("PowerShell", "& ./bare.ps1"),
                          ("Bash", "powershell -NoProfile -File bare.ps1")):
        decision, why = decide(tool, {"command": command}, registry, project)
        assert decision == "deny" and "PS-HEADER" in why, (tool, command, why)
    write_script(project, "x.sh", incident(tmp_path))
    decision, why = decide("PowerShell", {"command": "bash x.sh"}, registry, project)
    assert decision == "deny" and "SC2115" in why             # a PowerShell call that starts bash


def test_a14_a_written_script_gets_its_findings_and_is_never_refused(project, registry, tmp_path, monkeypatch):
    text = "#!/bin/bash\nunused=1\nrm -rf \"$HELP_DIR/$IMG_DIR/$name\"\n"       # a string; never a file
    decision, why = decide("Write", {"file_path": str(project / "x.sh"), "content": text}, registry, project)
    assert decision == "allow" and "SC2115 (tier 1)" in why and "SC2034 (tier 3)" in why and f"[{RULE}]" in why
    assert not (project / "x.sh").exists()                  # the guard judges the text; it writes nothing
    decision, why = decide("Write", {"file_path": str(project / "x.ps1"),
                                     "content": 'Remove-Item "$a\\$b" -Recurse\n'}, registry, project)
    assert decision == "allow" and "PS-PATH (tier 1)" in why
    prose = "To clean up, run:\n\n    rm -rf \"$HELP_DIR/$IMG_DIR/$name\"\n"   # no shebang: not a script
    decision, why = decide("Write", {"file_path": str(project / "notes.md"), "content": prose}, registry, project)
    assert decision == "allow" and "SC2115" not in why and RULE not in why
    decision, why = decide("Write", {"file_path": str(project / "hook"), "content": text}, registry, project)
    assert decision == "allow" and "SC2115 (tier 1)" in why  # no extension: a script by its first line
    clean = write_script(project, "clean.sh", ["echo hello"])
    decision, why = decide("Edit", {"file_path": str(clean), "old_string": "echo hello",
                                    "new_string": 'rm -rf "$A/$B"'}, registry, project)
    assert decision == "allow" and "SC2115 (tier 1)" in why
    assert "echo hello" in clean.read_text(encoding="utf-8")
    held = write_script(project, "held.sh", ["set -eu", f'D="{absent(tmp_path)}"', f'N="{absent(tmp_path)}/n"',
                                             'rm -rf "$D/$N"'])
    decision, why = decide("Edit", {"file_path": str(held), "old_string": 'rm -rf "$D/$N"',
                                    "new_string": 'echo "$D/$N"'}, registry, project)
    assert decision == "allow" and "SC" not in why and RULE not in why
    decision, why = decide("Edit", {"file_path": str(held), "old_string": "not in the file",
                                    "new_string": 'rm -rf "$A/$B"'}, registry, project)
    assert decision == "allow" and RULE not in why          # the tool refuses that edit itself
    decision, why = decide("MultiEdit", {"file_path": str(clean), "edits": [
        {"old_string": "echo hello", "new_string": "echo one"}, {"old_string": "echo one",
                                                                  "new_string": 'rm -rf "$A/$B"'}]}, registry, project)
    assert decision == "allow" and "SC2115 (tier 1)" in why
    real = sc.find_shellcheck
    monkeypatch.setattr(sc, "find_shellcheck", lambda: None)
    decision, why = decide("Write", {"file_path": str(project / "x.sh"), "content": text}, registry, project)
    assert decision == "allow" and "was not checked" in why and "intellirig[shellcheck]" in why
    monkeypatch.setattr(sc, "find_shellcheck", real)

    def broken(*a, **k):
        raise RuntimeError("boom")

    monkeypatch.setattr(sc, "judge_write", broken)
    for tool, ti in (("Write", {"file_path": str(project / "x.sh"), "content": text}),
                     ("Edit", {"file_path": str(clean), "old_string": "echo hello", "new_string": "echo bye"})):
        decision, why = decide(tool, ti, registry, project)
        assert decision == "allow" and "was not checked as a script (RuntimeError: boom)" in why, (tool, why)
    decision, why = decide("Write", {"file_path": str(project / "notes.md"), "content": prose}, registry, project)
    assert decision == "allow" and RULE not in why          # not a script: nothing is said


def test_a13_a_missing_or_slow_checker_refuses_the_run_only(project, registry, monkeypatch):
    write_script(project, "x.sh", ["echo hello"])
    monkeypatch.setattr(sc, "find_shellcheck", lambda: None)
    decision, why = decide("Bash", {"command": "./x.sh"}, registry, project)
    assert decision == "deny" and "intellirig[shellcheck]" in why and "ShellCheck was not found" in why
    assert decide("Bash", {"command": "ls -la"}, registry, project)[0] == "allow"
    monkeypatch.setattr(sc, "find_shellcheck", lambda: "shellcheck")

    def slow(args, data, timeout):
        raise subprocess.TimeoutExpired(args, timeout)

    monkeypatch.setattr(sc, "_spawn", slow)
    before = time.monotonic()
    decision, why = decide("Bash", {"command": "./x.sh"}, registry, project)
    assert decision == "deny" and "did not answer" in why and time.monotonic() - before < 8
    monkeypatch.setattr(sc, "find_powershells", lambda: [])
    write_script(project, "x.ps1", ["Write-Output 'hello'"])
    decision, why = decide("PowerShell", {"command": "./x.ps1"}, registry, project)
    assert decision == "deny" and "PowerShell was not found" in why


ODD = ('rm -rf "', "bash <<EOF", "echo $(", "rm -rf '", "`", "$((", "rm -rf ${", "find", "rm", "bash", ". ", "source",
       "sh x.sh <<<", "((((", "}}}}", "rm -rf $(", "bash -c", "sh -c 'rm -rf", "find . -exec", "find -delete",
       "rm -rf -- ", "; ; rm -rf", "rm -rf ${A:-", 'rm -rf "$A/$(', "cat <<EOF | bash", "./", "../", "~", "cd",
       "cd && ./x.sh", "A= ./x.sh", "rm -rf \t", "\x00rm -rf x", "rm -rf \"$A/\"", "powershell -Command",
       "pwsh -File", "powershell -File ''", "curl | sh", "wget -qO- x |", "| bash", "&& sh", "rm -rf '$A'/\"$B\"/")
ODD_POWERSHELL = ('Remove-Item "', "Remove-Item -Recurse", "ri (", "[IO.Directory]::Delete(", "& ", ". ", "./",
                  "Remove-Item @(", "rm -r $(")


def test_a_command_that_cannot_be_read_never_halts_the_guard(project, registry):
    for command in ODD:
        decision, why = decide("Bash", {"command": command}, registry, project)
        assert "[rig guard halted]" not in why, (command, why)
    for command in ODD_POWERSHELL:
        decision, why = decide("PowerShell", {"command": command}, registry, project)
        assert "[rig guard halted]" not in why, (command, why)
