# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The script check (H-27): what is refused, what goes to the agent or a person, and that nothing is ever run.

Every test here judges text. No test starts a script: the process starter is fenced, each test keeps a canary
file, and a fixture written to disk with a deleting command exits on its first line and aims at a folder that
does not exist (decisions 23 to 25). Under H-27's decision 29 this module passes in a throwaway container and in
Windows Sandbox before its first run on a developer's machine: `python tests/isolated/run.py`.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import sysconfig
import time
from pathlib import Path

import pytest

from intellirig import script_check as sc

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests" / "isolated"))
import fence                                              # noqa: E402
from fence import absent, write_script                    # noqa: E402

GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t",
           "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@example.invalid"}


@pytest.fixture(autouse=True)
def fenced(monkeypatch, tmp_path):
    """Fail a test that starts anything but ShellCheck, PowerShell with the helper, or git; keep a canary."""
    started, canary = fence.install(monkeypatch, tmp_path)
    monkeypatch.chdir(tmp_path)
    yield started
    fence.alive(canary)


def roomy(cfg=None) -> dict:
    """A config whose `scripts.seconds` is 60, as `--check <file>` allows (H-30, decision 26): a test about
    findings still starts the real tool, but no longer races a shared runner's start-up time. The tests about the
    limit itself set their own budget."""
    cfg = json.loads(json.dumps(cfg or {}))
    cfg.setdefault("scripts", {}).setdefault("seconds", 60)
    return cfg


ROOMY = roomy()


def call(command, tmp_path, tool="Bash", language=None, cfg=None, seen=None, cwd=None):
    language = language or ("powershell" if tool == "PowerShell" else "shell")
    return sc.judge_call(command, tool, cwd or tmp_path, tmp_path, roomy(cfg), language, seen)


def incident(tmp_path) -> list[str]:
    return [f'HELP_DIR="{absent(tmp_path)}"', f'IMG_DIR="{absent(tmp_path)}/img"', "for name in one two; do",
            '  rm -rf "$HELP_DIR/$IMG_DIR/$name"', "done"]


# --- the fence ---------------------------------------------------------------------------------------------------------

def test_a22_the_starter_takes_three_shapes_and_nothing_else():
    helper = str(sc.HELPER)
    assert sc.allowed(["shellcheck", "--norc", "--format=json1", "--shell=bash", "-"]) == "shellcheck"
    assert sc.allowed(["C:/py/Scripts/shellcheck.exe", "--version"]) == "shellcheck"
    assert sc.allowed(["pwsh", *sc.PS_FLAGS, helper]) == "powershell"
    assert sc.allowed(["powershell.exe", *sc.PS_FLAGS, helper]) == "powershell"
    assert sc.allowed(["git", "-C", ".", "show", ":x.sh"]) == "git"
    for args in (
        ["powershell", "-NoProfile", "-Command", "Write-Output 1"],
        ["pwsh", *sc.PS_FLAGS[:-1], "-Command", "-"],
        ["bash", "-c", "true"],
        ["sh", "x.sh"],
        ["powershell", *sc.PS_FLAGS, "x.ps1"],
        ["pwsh", *sc.PS_FLAGS, helper, "x.ps1"],
        ["shellcheck", "--norc", "--format=json1", "--shell=bash", "x.sh"],
        ["shellcheck", "x.sh"],
        ["git", "-C", ".", "clean", "-fdx"],
        ["git", "clean"],
        ["python", "x.py"],
    ):
        with pytest.raises(sc.NotAllowed):
            sc.allowed(args)
        with pytest.raises(sc.NotAllowed):
            sc.start(args, None, sc.Budget())


def test_a23_a_test_that_starts_a_shell_on_a_fixture_fails(tmp_path):
    script = write_script(tmp_path, "x.sh", ["echo hello"])
    for args in (["bash", str(script)], ["sh", str(script)], ["powershell", "-File", str(script)]):
        with pytest.raises(AssertionError):
            subprocess.run(args, capture_output=True)
    with pytest.raises(AssertionError):
        subprocess.run("echo hello", shell=True, capture_output=True)


def test_a22_a_deleting_fixture_must_be_inert(tmp_path):
    with pytest.raises(AssertionError):                     # no `exit 0` first
        write_script(tmp_path, "a.sh", [f'D="{absent(tmp_path)}"', 'rm -rf "$D/x"'], first="set -eu")
    with pytest.raises(AssertionError):                     # a variable not aimed at the absent folder
        write_script(tmp_path, "b.sh", ['D="$HOME"', 'rm -rf "$D/x"'])
    with pytest.raises(AssertionError):                     # a fixed absolute path
        write_script(tmp_path, "c.sh", ["rm -rf /usr/share"])
    with pytest.raises(AssertionError):
        write_script(tmp_path, "d.ps1", ["Remove-Item \"$a\\$b\" -Recurse"])
    assert not list(tmp_path.glob("*.sh")) and not list(tmp_path.glob("*.ps1"))


# --- reading shell -----------------------------------------------------------------------------------------------------

def test_the_reader_keeps_quoted_text_inside_its_word():
    cmds, comments = sc.lex("echo 'rm -rf \"$D/\"' # a note\nrm -fR \"$D/\"* && cd \"$X\" || exit\n")
    names = [sc.split_command(c)[0] for c in cmds]
    assert names == ["echo", "rm", "cd", "exit"]
    assert comments == [(1, "# a note")]
    assert sc.recursive_rm(sc.split_command(cmds[1])[1])[0] is True
    for flags in ("-r", "-R", "-rf", "-fr", "-Rf", "--recursive", "-vfr"):
        assert sc.recursive_rm([flags, "x"])[0], flags
    for flags in ("-f", "-i", "--force", "-v"):
        assert not sc.recursive_rm([flags, "x"])[0], flags
    assert sc.recursive_rm(["--", "-r"]) == (False, ["-r"])


def test_the_reader_reads_a_heredoc_and_what_runs_inside_a_substitution():
    text = "cat > x.sh <<'EOF'\nrm -rf \"$A/$B\"\nEOF\nbash x.sh\necho \"$(rm -rf \"$C/\")\"\n"
    cmds, _ = sc.lex(text)
    cat = cmds[0]
    assert cat.redirects == [(">", "x.sh")] and cat.heredocs == [("EOF", "rm -rf \"$A/$B\"\n", True)]
    assert [sc.split_command(c)[0] for c in cmds] == ["cat", "bash", "echo", "rm"]
    assert cmds[1].line == 4 and cmds[3].line == 5


def test_a_path_is_reduced_to_what_cannot_be_empty():
    assert sc.reduce_path('"$D/"') == ("/", True)
    assert sc.reduce_path('"$A/$B"') == ("/", True)
    assert sc.reduce_path("$D") == ("", True)
    assert sc.reduce_path('"$D/out"') == ("/out", True)
    assert sc.reduce_path('"${D:?}/"') == ("X/", True)
    assert sc.reduce_path('"${D:?must be set}/${E?}"') == ("X/X", True)
    assert sc.reduce_path("'$D/'") == ("$D/", False)
    assert sc.reduce_path("build/out") == ("build/out", False)
    assert sc.reduce_path('"$(pwd)/"') == ("/", True)


def test_a_file_is_a_script_by_its_extension_then_its_first_line():
    assert sc.language_of("x.sh", None) == "shell" and sc.language_of("X.PS1", None) == "powershell"
    assert sc.language_of("pre-commit", b"#!/bin/sh\necho\n") == "shell"
    assert sc.language_of("run", b"#!/usr/bin/env -S bash -eu\n") == "shell"
    assert sc.language_of("run", b"#!/usr/bin/env pwsh\n") == "powershell"
    assert sc.language_of("x.py", b"#!/usr/bin/env python3\n") is None
    assert sc.language_of("tool", b"\x7fELF\x02\x01") is None
    assert sc.shebang(b"#!/bin/bash -eu\n") == ("bash", "-eu")
    assert sc.dialect_of("x.sh", b"#!/bin/zsh\n") == "bash" and sc.dialect_of("x.ksh", b"echo\n") == "ksh"
    assert sc.dialect_of("x", b"#!/bin/sh\n") == "sh" and sc.dialect_of("x", b"#!/bin/ash\n") == "dash"


# --- A1 to A5: what runs is what is checked ---------------------------------------------------------------------------

def test_a1_the_incident_is_refused_on_every_route_and_the_fixed_script_runs(tmp_path):
    write_script(tmp_path, "x.sh", incident(tmp_path))
    for command in ("./x.sh", "bash x.sh", "sh x.sh", "source x.sh", ". x.sh", "bash -eu x.sh", "sudo ./x.sh ."):
        v = call(command, tmp_path)
        assert v["decision"] == "deny", command
        assert "SC2115" in v["detail"] and "line 6" in v["detail"], v["detail"]
        assert "$HELP_DIR/$IMG_DIR/$name" in v["detail"]
    write_script(tmp_path, "fixed.sh", [
        "set -euo pipefail", f'HELP_DIR="{absent(tmp_path)}"', f'IMG_DIR="{absent(tmp_path)}/img"', "for name in one two; do",
        '  rm -rf "${HELP_DIR:?}/${IMG_DIR:?}/${name:?}"', "done"])
    for command in ("./fixed.sh", "bash fixed.sh"):
        assert call(command, tmp_path)["decision"] is None, command


def test_a2_inline_commands_get_the_first_tier_only(tmp_path, fenced):
    for command, code in (('rm -rf "$D/$n"', "SC2115"), ('rm -fR "$D/"*', "SC2115"), ("rm -rf /usr/share", "SC2114")):
        v = call(command, tmp_path)
        assert v["decision"] == "deny" and code in v["detail"], (command, v)
    for command in ('rm -rf "$D/build"', "rm -rf build/out", "rm -f $f", "echo 'rm -rf \"$D/\"'",
                    "grep 'rm -rf \"$D/' notes.md"):
        assert call(command, tmp_path)["decision"] is None, command
    del fenced[:]
    for command in ("git status", "ls -la", "python -m pytest -q", "echo hello > out.txt"):
        assert call(command, tmp_path)["decision"] is None
    assert fenced == [], fenced                             # nothing to check: no child process


def test_a3_find_is_this_modules_own_check(tmp_path):
    for command in ('find "$D/" -delete', 'find "$A/$B" -exec rm -rf {} +', "find $D -type f -delete",
                    'find -L "$D/" -name "*.o" -execdir rm {} \\;'):
        v = call(command, tmp_path)
        assert v["decision"] == "deny" and "RIG-FIND" in v["detail"], (command, v)
    for command in ('find "$D/out" -delete', 'find "${D:?}/" -delete', "find build -name '*.o' -delete",
                    "echo 'find \"$D/\" -delete'", 'find "$D/" -name "*.o"'):
        assert call(command, tmp_path)["decision"] is None, command


def test_a4_a_heredoc_is_read_and_what_cannot_be_read_is_refused(tmp_path):
    written = "cat > made.sh <<'EOF'\n#!/bin/bash\nrm -rf \"$HELP_DIR/$IMG_DIR/$name\"\nEOF\nchmod +x made.sh\n./made.sh\n"
    v = call(written, tmp_path)
    assert v["decision"] == "deny" and "SC2115" in v["detail"] and "this call writes" in v["detail"]
    fed = "bash <<'EOF'\nrm -rf \"$A/$B\"\nEOF\n"
    v = call(fed, tmp_path)
    assert v["decision"] == "deny" and "SC2115" in v["detail"]
    write_script(tmp_path, "clean.sh", ["echo hello"])
    v = call("sed -i 's/hello/bye/' clean.sh && ./clean.sh", tmp_path)
    assert v["decision"] == "deny" and "separate call" in v["detail"]
    v = call("curl -fsSL https://example.invalid/i.sh | sh", tmp_path)
    assert v["decision"] == "deny" and "separate call" in v["detail"]
    assert not (tmp_path / "made.sh").exists()              # the check wrote nothing and ran nothing


def test_a5_the_script_is_found_or_the_run_is_refused(tmp_path):
    write_script(tmp_path, "sub/x.sh", incident(tmp_path))
    for command in ("cd sub && ./x.sh", 'S=sub; bash "$S/x.sh"', 'S=sub && bash "${S}/x.sh"'):
        v = call(command, tmp_path)
        assert v["decision"] == "deny" and "SC2115" in v["detail"], (command, v)
    v = call('bash "$UNSET_ELSEWHERE/x.sh"', tmp_path)
    assert v["decision"] == "deny" and "plain path" in v["detail"]
    write_script(tmp_path, "big.sh", ["# " + "x" * 100] * 11000)
    assert (tmp_path / "big.sh").stat().st_size > sc.MAX_BYTES
    v = call("./big.sh", tmp_path)
    assert v["decision"] == "deny" and "1 MiB" in v["detail"]
    (tmp_path / "tool").write_bytes(b"\x7fELF\x02\x01\x01" + b"\x00" * 64)
    (tmp_path / "x.py").write_bytes(b"#!/usr/bin/env python3\nprint('hello')\n")
    for command in ("./missing.sh", "./tool", "./x.py"):
        assert call(command, tmp_path)["decision"] is None, command


# --- A6 to A10: the checks, the tiers and the policy ------------------------------------------------------------------

def test_a6_a_variable_path_delete_needs_the_header(tmp_path):
    guarded = [f'D="{absent(tmp_path)}"', 'rm -rf "${D:?}/out"']
    write_script(tmp_path, "none.sh", guarded)
    write_script(tmp_path, "e-only.sh", ["set -e"] + guarded)
    for name in ("none.sh", "e-only.sh"):
        v = call(f"./{name}", tmp_path)
        assert v["decision"] == "deny" and "RIG-HEADER" in v["detail"], (name, v)
    for i, header in enumerate(("set -eu", "set -euo pipefail", "set -o errexit -o nounset", "set -e; set -u")):
        write_script(tmp_path, f"ok{i}.sh", [header] + guarded)
        assert call(f"./ok{i}.sh", tmp_path)["decision"] is None, header
    write_script(tmp_path, "flags.sh", guarded, top="#!/bin/bash -eu")
    assert call("./flags.sh", tmp_path)["decision"] is None
    write_script(tmp_path, "late.sh", guarded + ["set -eu"])
    assert "RIG-HEADER" in call("./late.sh", tmp_path)["detail"]
    write_script(tmp_path, "fixed.sh", ["rm -rf build/"])
    assert call("./fixed.sh", tmp_path)["decision"] is None
    write_script(tmp_path, "cd.sh", [f'D="{absent(tmp_path)}"', 'cd "$D"', "rm -rf build"])
    v = call("./cd.sh", tmp_path)
    assert v["decision"] == "deny" and "SC2164" in v["detail"]


def test_a7_a_directive_an_rc_file_a_parse_error_and_carriage_returns(tmp_path):
    body = [f'D="{absent(tmp_path)}"', f'N="{absent(tmp_path)}/none"']
    write_script(tmp_path, "quiet.sh", ["set -eu"] + body + ["# shellcheck disable=SC2115", 'rm -rf "$D/$N"'])
    v = call("./quiet.sh", tmp_path)
    assert v["decision"] == "deny" and "RIG-DIRECTIVE" in v["detail"] and "SC2115" not in v["detail"].split("RIG-")[0]
    (tmp_path / ".shellcheckrc").write_text("disable=SC2115,SC2164\n", encoding="utf-8")
    write_script(tmp_path, "rc.sh", ["set -eu"] + body + ['rm -rf "$D/$N"'])
    v = call("./rc.sh", tmp_path)
    assert v["decision"] == "deny" and "SC2115" in v["detail"]
    write_script(tmp_path, "broken.sh", ["if true; then", "  echo yes"])
    v = call("./broken.sh", tmp_path)
    assert v["decision"] == "deny" and re.search(r"SC10\d\d", v["detail"])
    write_script(tmp_path, "crlf.sh", ["echo one", "echo two"], eol="\r\n")
    v = call("./crlf.sh", tmp_path)
    assert v["decision"] == "deny" and "SC1017" in v["detail"]
    write_script(tmp_path, "lf.sh", ["echo one", "echo two"])
    assert call("./lf.sh", tmp_path)["decision"] is None     # the check adds no carriage return of its own
    for item, covered in (("SC2115", True), ("2114", True), ("SC2086", False), ("all", True), ("SC1000-SC1999", True),
                          ("SC2000-SC2100", False), ("SC2100-SC2200", True), ("SC1090", True)):
        assert sc._covers_first(item) is covered, item


def test_a8_the_tiers_at_a_run(tmp_path):
    write_script(tmp_path, "quote.sh", [f'f="{absent(tmp_path)}/one file"', "rm -f $f"])
    v = call("./quote.sh", tmp_path)
    assert v["decision"] == "deny" and "SC2086" in v["detail"] and "(tier 2)" in v["detail"]
    assert 'fix: rm -f "$f"' in v["detail"]
    assert v["refused"] == [["quote.sh", "SC2086", "rm -f $f"]]
    write_script(tmp_path, "unset.sh", ['cp "$src" dest'])
    v = call("./unset.sh", tmp_path)
    assert v["decision"] == "deny" and "SC2154" in v["detail"] and "(tier 2)" in v["detail"]
    write_script(tmp_path, "echo.sh", ['v="a b"', "echo $v"])
    assert call("./echo.sh", tmp_path)["decision"] is None
    write_script(tmp_path, "unused.sh", ["unused=1", "echo hello"])
    v = call("./unused.sh", tmp_path)
    assert v["decision"] == "warn" and "SC2034" in v["detail"] and "(tier 3)" in v["detail"]
    write_script(tmp_path, "pipe.sh", ["cat notes.md | grep word"])
    assert call("./pipe.sh", tmp_path)["decision"] is None


def test_a9_fix_then_a_person(tmp_path):
    write_script(tmp_path, "quote.sh", [f'f="{absent(tmp_path)}/one file"', "rm -f $f"])
    first = call("./quote.sh", tmp_path)
    assert first["decision"] == "deny" and first["refused"]
    again = call("./quote.sh", tmp_path, seen=first["refused"])
    assert again["decision"] == "ask" and "SC2086" in again["detail"] and again["refused"] == []
    write_script(tmp_path, "quote.sh", [f'f="{absent(tmp_path)}/one file"', 'rm -f "$f"'])
    assert call("./quote.sh", tmp_path, seen=first["refused"])["decision"] is None
    write_script(tmp_path, "quote.sh", [f'f="{absent(tmp_path)}/one file"', "rm -f $f"])
    assert call("./quote.sh", tmp_path, seen=[])["decision"] == "deny"      # a new session knows nothing
    write_script(tmp_path, "many.sh", [f"unused{i}=1" for i in range(7)] + ["echo hello"])
    v = call("./many.sh", tmp_path)
    assert v["decision"] == "warn" and v["detail"].count("SC2034") == 5 and "and 2 more" in v["detail"]


def test_a10_the_policy_is_the_projects(tmp_path, fenced, monkeypatch, capsys):
    write_script(tmp_path, "unset.sh", ['cp "$src" dest'])
    v = call("./unset.sh", tmp_path, cfg={"scripts": {"tiers": {"2154": 3}}})
    assert v["decision"] == "warn" and "SC2154" in v["detail"] and "(tier 3)" in v["detail"]
    assert sc.policy_problems({"tiers": {"SC2115": 3}})
    assert sc.policy_problems({"tiers": {"SC1073": 0}})
    assert not sc.policy_problems({"tiers": {"SC2115": {"tier": 3, "reason": "the paths are checked above"}}})
    assert not sc.policy_problems({"tiers": {"2154": 2}, "enforce": True})
    assert sc.policy_problems({"tiers": {"2154": 7}}) and sc.policy_problems({"enforce": "yes"})
    script = write_script(tmp_path, "vendor/configure.sh", incident(tmp_path))
    digest = hashlib.sha256(script.read_bytes()).hexdigest()
    item = {"path": "vendor/configure.sh", "sha256": digest, "reason": "generated by the build tool"}
    assert not sc.policy_problems({"accepted": [item]})
    assert sc.policy_problems({"accepted": [{"path": "vendor/configure.sh", "sha256": digest}]})
    assert sc.policy_problems({"accepted": [{"path": "vendor/configure.sh", "sha256": "abc", "reason": "x"}]})
    del fenced[:]
    assert call("./vendor/configure.sh", tmp_path, cfg={"scripts": {"accepted": [item]}})["decision"] is None
    assert fenced == []                                     # an accepted script starts no child process
    script.write_bytes(script.read_bytes() + b"# one more line\n")
    v = call("./vendor/configure.sh", tmp_path, cfg={"scripts": {"accepted": [item]}})
    changed = hashlib.sha256(script.read_bytes()).hexdigest()
    assert v["decision"] == "deny" and changed in v["detail"] and '"path": "vendor/configure.sh"' in v["detail"]
    from intellirig import config as rig_config
    monkeypatch.setattr(rig_config, "load", lambda *a, **k: (tmp_path, {}))
    assert sc.main(["vendor/configure.sh"]) == 1
    printed = capsys.readouterr().out
    assert "SC2115 (tier 1)" in printed and "vendor/configure.sh: " in printed


# --- A11, A12, A24: PowerShell ----------------------------------------------------------------------------------------

def powershells() -> list[str]:
    found = sc.find_powershells()
    stems = {Path(p).name.lower().replace(".exe", "") for p in found}
    need = "powershell" if sys.platform == "win32" else "pwsh"
    assert need in stems, f"`{need}` is not on this machine: the PowerShell tests need it, and are never skipped"
    return found


PS_REFUSED = ('Remove-Item "$a\\$b" -Recurse -Force', 'rm "$a/$b" -r', "ri ($a + '\\' + $b) -Recurse",
              "Remove-Item (Join-Path $root $name) -Recurse", '[IO.Directory]::Delete("$a\\$b", $true)',
              '[System.IO.Directory]::Delete($a + "\\" + $b, $true)', 'Remove-Item -Path "$a\\" -Recurse',
              'del -Recurse -LiteralPath "$a/$b/$c"', "Remove-Item -Rec (Join-Path -Path $root -ChildPath $name)")
PS_ALLOWED = ("Write-Output 'Remove-Item \"$a\\$b\" -Recurse'", "Remove-Item -LiteralPath (Join-Path $root 'out') -Recurse",
              'Remove-Item "$a\\out" -Recurse', 'Remove-Item "$a\\$b"', "Remove-Item out -Recurse",
              'Remove-Item "$a\\$b" -Recurse:$false', "Get-ChildItem $a -Recurse")


def test_a11_a24_powershell_deletes_under_every_powershell_here(tmp_path):
    pol = sc.policy(ROOMY)
    for program in powershells():
        for code in PS_REFUSED:
            found = sc.judge_powershell(code.encode("utf-8"), is_file=False, pol=pol, program=program)
            assert [f.code for f in found] == ["PS-PATH"], (program, code, found)
        for code in PS_ALLOWED:
            assert sc.judge_powershell(code.encode("utf-8"), is_file=False, pol=pol, program=program) == [], (
                program, code)
    for code in PS_REFUSED[:5]:
        v = call(code, tmp_path, tool="PowerShell")
        assert v["decision"] == "deny" and "PS-PATH" in v["detail"], (code, v)
    for code in PS_ALLOWED[:3]:
        assert call(code, tmp_path, tool="PowerShell")["decision"] is None, code
    v = call('powershell -NoProfile -Command "Remove-Item \\"$a\\\\$b\\" -Recurse"', tmp_path, language="powershell")
    assert v["decision"] == "deny" and "PS-PATH" in v["detail"]     # a Bash call that starts PowerShell


def test_a12_a24_a_powershell_file_needs_its_header_on_every_route(tmp_path):
    root = absent(tmp_path)
    delete = [f"$root = '{root}'", 'Remove-Item "$root\\out" -Recurse -Force']
    header = ["Set-StrictMode -Version Latest", "$ErrorActionPreference = 'Stop'"]
    write_script(tmp_path, "bare.ps1", delete)
    write_script(tmp_path, "safe.ps1", header + delete)
    write_script(tmp_path, "late.ps1", delete + header)
    write_script(tmp_path, "fixed.ps1", ["Remove-Item out -Recurse -Force"])
    write_script(tmp_path, "broken.ps1", ["if ($true) {", "  Write-Output 'yes'"])
    pol = sc.policy(ROOMY)
    verdicts = {}
    for program in powershells():
        for name in ("bare.ps1", "safe.ps1", "late.ps1", "fixed.ps1", "broken.ps1"):
            found = sc.judge_powershell((tmp_path / name).read_bytes(), is_file=True, pol=pol, program=program)
            verdicts.setdefault(name, set()).add(tuple(sorted({f.code for f in found})))
    assert verdicts == {"bare.ps1": {("PS-HEADER",)}, "safe.ps1": {()}, "late.ps1": {("PS-HEADER",)},
                        "fixed.ps1": {()}, "broken.ps1": {("PS-PARSE",)}}, verdicts
    routes = (("& ./bare.ps1", "PowerShell"), ("./bare.ps1", "PowerShell"), (".\\bare.ps1", "PowerShell"),
              (". .\\bare.ps1", "PowerShell"), ("powershell -File bare.ps1", "PowerShell"),
              ("powershell -NoProfile -File bare.ps1", "Bash"), ("pwsh ./bare.ps1", "Bash"))
    for command, tool in routes:
        v = call(command, tmp_path, tool=tool, language="powershell")
        assert v["decision"] == "deny" and "PS-HEADER" in v["detail"], (command, tool, v)
        assert call(command.replace("bare", "safe"), tmp_path, tool=tool, language="powershell")["decision"] is None
    assert call("./fixed.ps1", tmp_path, tool="PowerShell")["decision"] is None
    v = call("./broken.ps1", tmp_path, tool="PowerShell")
    assert v["decision"] == "deny" and "PS-PARSE" in v["detail"]


def test_a22_the_helper_only_parses():
    """The helper read by its own parser: what it calls, by name."""
    text = sc.HELPER.read_bytes()
    for program in powershells():
        facts = sc.powershell_facts(text, sc.Budget(60.0), program)
        assert facts["errors"] == [] and facts["deletes"] == [], facts
        assert facts["operators"] == [], facts["operators"]             # no call and no dot-source operator
        commands = set(facts["commands"])
        assert not commands & {"invoke-expression", "iex", "invoke-command", "icm", "remove-item", "rm", "del",
                               "erase", "rd", "ri", "rmdir", "start-process", "saps", "start", "invoke-item", "ii",
                               "foreach-object", "where-object", "clear-content", "set-content", "out-file"}, commands
        assert not set(facts["members"]) & {"invoke", "invokereturnasis", "invokewithcontext", "create", "delete",
                                            "start"}, facts["members"]
        assert facts["strict"] > 0 and facts["stop"] > 0


# --- A13: the tools ----------------------------------------------------------------------------------------------------

def test_a13_a_missing_or_broken_tool_refuses_the_run_and_nothing_else(tmp_path, monkeypatch):
    write_script(tmp_path, "x.sh", ["echo hello"])
    write_script(tmp_path, "x.ps1", ["Write-Output 'hello'"])
    real = sc.find_shellcheck
    monkeypatch.setattr(sc, "find_shellcheck", lambda: None)
    v = call("./x.sh", tmp_path)
    assert v["decision"] == "deny" and "intellirig[shellcheck]" in v["detail"] and "not found on PATH" in v["detail"]
    assert sysconfig.get_path("scripts") in v["detail"]
    for command in ("ls -la", "git status", "python -m pytest"):
        assert call(command, tmp_path)["decision"] is None
    assert "was not checked" in sc.judge_write("x.sh", "echo hello\n", ROOMY)
    monkeypatch.setattr(sc, "find_shellcheck", real)

    def slow(args, data, timeout):
        raise subprocess.TimeoutExpired(args, timeout)

    monkeypatch.setattr(sc, "_spawn", slow)
    before = time.monotonic()
    v = call("./x.sh", tmp_path)
    assert v["decision"] == "deny" and "did not answer" in v["detail"] and time.monotonic() - before < 8
    monkeypatch.setattr(sc, "_spawn", lambda args, data, timeout: subprocess.CompletedProcess(args, 1, b"not json", b""))
    v = call("./x.sh", tmp_path)
    assert v["decision"] == "deny" and "cannot be read" in v["detail"]
    monkeypatch.setattr(sc, "find_powershells", lambda: [])
    v = call("./x.ps1", tmp_path, tool="PowerShell")
    assert v["decision"] == "deny" and "PowerShell was not found" in v["detail"]
    with pytest.raises(sc.ToolProblem):
        sc.start(["shellcheck", "--version"], None, sc.Budget(0.0))     # the budget is spent before anything starts


# --- H-30, section E: the check's time is the project's to set ----------------------------------------------------------

def test_h30_a22_scripts_seconds_is_checked_and_reaches_every_judged_call(tmp_path, monkeypatch):
    from intellirig.config import scripts_problems
    assert scripts_problems({}) == [] and scripts_problems({"seconds": 20}) == []
    assert scripts_problems({"seconds": 1}) == [] and scripts_problems({"seconds": 120}) == []
    for bad in (0, 121, "x", True, None):
        assert scripts_problems({"seconds": bad}) == ["scripts.seconds: a number of seconds from 1 to 120"], bad
    write_script(tmp_path, "x.sh", ["echo hello"])
    write_script(tmp_path, "x.ps1", ["Write-Output 'hello'"])
    given = []

    def answer(args, data, timeout):
        given.append(timeout)
        out = b'{"comments": []}' if "shellcheck" in Path(args[0]).name.lower() else b'{"deletes": [], "errors": []}'
        return subprocess.CompletedProcess(args, 0, out, b"")

    monkeypatch.setattr(sc, "_spawn", answer)
    monkeypatch.setattr(sc, "find_shellcheck", lambda: "shellcheck")
    monkeypatch.setattr(sc, "find_powershells", lambda: ["pwsh"])
    for cfg, most in (({}, 7), ({"scripts": {"seconds": 20}}, 20)):
        for command, tool in (("./x.sh", "Bash"), ("./x.ps1", "PowerShell")):
            given.clear()
            assert sc.judge_call(command, tool, tmp_path, tmp_path, cfg, "powershell" if tool == "PowerShell"
                                 else "shell")["decision"] is None
            # compared at a millisecond: with two equal readings of the clock, `end - now` can round a few
            # femtoseconds above the seconds it was given (H-36; tier 1 on e34d564, Windows: 20.00000000000003)
            assert given and most - 1 < round(given[0], 3) <= most, (cfg, command, given)
        given.clear()
        sc.judge_write("y.sh", "#!/bin/sh\necho hello\n", cfg)
        assert given and most - 1 < round(given[0], 3) <= most, (cfg, given)


def test_h30_a23_a_refusal_for_time_says_the_seconds_it_had_and_names_the_setting(monkeypatch):
    with pytest.raises(sc.ToolProblem) as spent:
        sc.start(["shellcheck", "--version"], None, sc.Budget(0.0, setting=True))
    assert "ran out of its 0 seconds" in str(spent.value) and "`scripts.seconds` in rig.config.json" in str(spent.value)

    def slow(args, data, timeout):
        raise subprocess.TimeoutExpired(args, timeout)

    monkeypatch.setattr(sc, "_spawn", slow)
    with pytest.raises(sc.ToolProblem) as late:
        sc.start(["pwsh", *sc.PS_FLAGS, str(sc.HELPER)], b"", sc.budget_of(sc.policy({"scripts": {"seconds": 20}})))
    text = str(late.value)
    assert "did not answer within the check's 20 seconds" in text and "`scripts.seconds`" in text, text
    with pytest.raises(sc.ToolProblem) as gate:
        sc.start(["shellcheck", "--version"], None, sc.Budget(300.0))     # the commit gate's own budget
    text = str(gate.value)
    assert "300 seconds" in text and "7 seconds" not in text and "scripts.seconds" not in text, text


def test_h30_a24_powershell_alone_starts_without_telemetry_and_the_update_check(monkeypatch):
    monkeypatch.setenv("H30_MARKER", "kept")
    for program in ("pwsh", "/usr/bin/pwsh", "C:/Program Files/PowerShell/7/pwsh.exe", "powershell.exe"):
        env = sc.child_env([program, *sc.PS_FLAGS, str(sc.HELPER)])
        assert env["POWERSHELL_TELEMETRY_OPTOUT"] == "1" and env["POWERSHELL_UPDATECHECK"] == "Off", program
        assert env["H30_MARKER"] == "kept" and env["PATH"] == os.environ["PATH"], program
    assert sc.child_env(["shellcheck", "--version"]) is None
    assert sc.child_env(["git", "-C", ".", "rev-parse", "HEAD"]) is None
    seen = {}

    def run(args, **kw):
        seen[Path(args[0]).stem.lower()] = kw.get("env")
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(sc.subprocess, "run", run)
    sc._spawn(["pwsh", *sc.PS_FLAGS, str(sc.HELPER)], b"", 5)
    sc._spawn(["shellcheck", "--version"], None, 5)
    assert seen["pwsh"]["POWERSHELL_UPDATECHECK"] == "Off" and seen["shellcheck"] is None


def test_a13_shellcheck_is_found_beside_the_running_python(tmp_path, monkeypatch):
    scripts = tmp_path / "Scripts"
    scripts.mkdir()
    (scripts / "shellcheck.exe").write_bytes(b"")
    monkeypatch.setattr(sc.shutil, "which", lambda name: None)
    monkeypatch.setattr(sc.sysconfig, "get_path", lambda name: str(scripts))
    assert sc.find_shellcheck() == str(scripts / "shellcheck.exe")
    (scripts / "shellcheck.exe").unlink()
    assert sc.find_shellcheck() is None and str(scripts) in sc.shellcheck_absent()


# --- at writing --------------------------------------------------------------------------------------------------------

def test_a14_a_written_script_gets_every_finding_with_its_tier(tmp_path):
    text = "#!/bin/bash\nunused=1\nrm -rf \"$HELP_DIR/$IMG_DIR/$name\"\n"      # a string; never a file
    note = sc.judge_write("x.sh", text, ROOMY)
    assert "SC2115 (tier 1)" in note and "SC2034 (tier 3)" in note and "RIG-HEADER (tier 1)" in note
    note = sc.judge_write("x.ps1", 'Remove-Item "$a\\$b" -Recurse\n', ROOMY)
    assert "PS-PATH (tier 1)" in note and "PS-HEADER (tier 1)" in note
    assert sc.judge_write("notes.md", "rm -rf \"$A/$B\"\n", ROOMY) == ""
    assert sc.judge_write("clean.sh", "#!/bin/sh\necho hello\n", ROOMY) == ""
    assert "SC2115" in sc.judge_write("hook", "#!/bin/sh\nrm -rf \"$A/$B\"\n", ROOMY)


# --- A16 to A19: the commit gate --------------------------------------------------------------------------------------

def git(root, *args, data=None):
    env = dict(os.environ)
    env.update(GIT_ENV)
    done = subprocess.run(["git", "-C", str(root), *args], input=data, capture_output=True, env=env,
                          stdin=None if data is not None else subprocess.DEVNULL)
    assert done.returncode == 0, (args, done.stderr)
    return done.stdout.decode("utf-8", "replace").strip()


def stage(root, rel: str, text: str):
    """Stage a file's content without the file ever being on disk: the gate reads the index."""
    blob = git(root, "hash-object", "-w", "--stdin", data=text.encode("utf-8"))
    git(root, "update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}")


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    stage(root, "README.md", "a project\n")
    git(root, "commit", "-q", "-m", "first")
    return root


INCIDENT = "#!/bin/bash\nfor name in one two; do\n  rm -rf \"$HELP_DIR/$IMG_DIR/$name\"\ndone\n"


def test_a16_the_gate_reads_every_staged_script_whoever_wrote_it(repo, fenced):
    del fenced[:]
    stage(repo, "notes.md", "rm -rf \"$A/$B\"\n")
    assert sc.check(repo, {}) == ([], [])
    tools = [a for a in fenced if Path(a[0]).name.lower().replace(".exe", "") != "git"]
    assert tools == []                                      # no script staged: no checker started
    stage(repo, "tools/convert.sh", INCIDENT)
    stage(repo, "tools/clean.ps1", "Remove-Item \"$a\\$b\" -Recurse\n")
    stage(repo, "hooks/post-merge", "#!/bin/sh\nrm -rf /usr/share\n")
    stage(repo, "docs/guide.txt", "#!/bin/sh\nrm -rf /usr/share\n")
    fails, notes = sc.check(repo, {})
    text = "\n".join(fails)
    assert "tools/convert.sh: line 3: SC2115 (tier 1)" in text and "$HELP_DIR/$IMG_DIR/$name" in text
    assert "tools/clean.ps1: line 1: PS-PATH (tier 1)" in text
    assert "hooks/post-merge: line 2: SC2114 (tier 1)" in text
    assert "docs/guide.txt" not in text and "notes.md" not in text
    assert not (repo / "tools").exists()                    # nothing was written to disk to be read


def test_a17_the_gate_fails_on_what_is_new(repo):
    third = "#!/bin/bash\nunused=1\necho hello\n"
    stage(repo, "a.sh", third)
    first_tier = "#!/bin/bash\nset -eu\nrm -rf \"$D/$N\"\necho one\n"
    stage(repo, "b.sh", first_tier)
    git(repo, "commit", "-q", "-m", "scripts")
    stage(repo, "a.sh", third + "echo more\n")
    fails, notes = sc.check(repo, {})
    assert fails == [] and any("SC2034" in n and "not new" in n for n in notes)
    stage(repo, "a.sh", third + "f=$1\nrm -f $f\n")
    fails, notes = sc.check(repo, {})
    assert len(fails) == 1 and "SC2086 (tier 2)" in fails[0] and any("SC2034" in n for n in notes)
    git(repo, "update-index", "--force-remove", "a.sh")
    stage(repo, "a.sh", third)
    stage(repo, "b.sh", first_tier + "echo two\n")
    fails, _ = sc.check(repo, {})
    assert len(fails) == 1 and "b.sh: line 3: SC2115 (tier 1)" in fails[0]      # old as it is, a first tier fails
    item = {"path": "b.sh", "sha256": hashlib.sha256((first_tier + "echo two\n").encode()).hexdigest(),
            "reason": "generated"}
    fails, notes = sc.check(repo, {"scripts": {"accepted": [item]}})
    assert fails == [] and any("accepted" in n for n in notes)
    stage(repo, "b.sh", first_tier)
    git(repo, "update-index", "--force-remove", "a.sh")
    stage(repo, "renamed.sh", third)
    fails, _ = sc.check(repo, {})
    assert any("renamed.sh" in f and "SC2034 (tier 3)" in f for f in fails)     # no earlier version: all new


def test_a18_the_gate_reports_only_until_it_is_chosen(repo, monkeypatch, capsys):
    from intellirig import config as rig_config
    stage(repo, "tools/convert.sh", INCIDENT)
    monkeypatch.setattr(rig_config, "load", lambda *a, **k: (repo, {"scripts": {"enforce": False}}))
    assert sc.main(["--check"]) == 0
    assert "SC2115" in capsys.readouterr().out
    monkeypatch.setattr(rig_config, "load", lambda *a, **k: (repo, {"scripts": {"enforce": True}}))
    assert sc.main(["--check"]) == 1
    capsys.readouterr()
    monkeypatch.setattr(sc, "find_shellcheck", lambda: None)
    assert sc.main(["--check"]) == 1
    out = capsys.readouterr().out
    assert "not checked" in out and "intellirig[shellcheck]" in out
    git(repo, "update-index", "--force-remove", "tools/convert.sh")
    assert sc.main(["--check"]) == 0                        # ShellCheck absent and no script staged


def test_a19_one_verdict_whoever_asks(tmp_path, repo):
    cases = {
        "first.sh": ["set -eu", f'D="{absent(tmp_path)}"', f'N="{absent(tmp_path)}/none"', 'rm -rf "$D/$N"'],
        "second.sh": [f'f="{absent(tmp_path)}/one file"', "rm -f $f"],
        "third.sh": ["unused=1", "echo hello"],
    }
    pol = sc.policy(ROOMY)
    for name, rows in cases.items():
        path = write_script(tmp_path, name, rows)
        data = path.read_bytes()
        direct = [(f.code, f.line, f.tier) for f in sc.judge(data, "shell", is_file=True, pol=pol, name=name)]
        assert direct, name
        v = call(f"./{name}", tmp_path)
        for code, line, tier in direct:
            assert f"line {line}: {code} (tier {tier})" in v["detail"], (name, v)
        stage(repo, name, data.decode("utf-8"))
        fails, _ = sc.check(repo, {})
        for code, line, tier in direct:
            assert any(f"{name}: line {line}: {code} (tier {tier})" in f for f in fails), (name, fails)
        git(repo, "update-index", "--force-remove", name)
    assert json.dumps(sc.DEFAULTS)                          # the defaults are plain data


def test_a10_the_config_holds_the_same_defaults_and_refuses_a_bad_block():
    from intellirig import config as rig_config
    assert rig_config.DEFAULTS["scripts"] == sc.DEFAULTS
    cfg = rig_config.merged({"scripts": {"tiers": {"SC2154": 3}, "enforce": True}})
    assert rig_config.validate(cfg) == [] and cfg["scripts"]["quoting"] == ["SC2086"]
    cfg = rig_config.merged({"scripts": {"tiers": {"SC2115": 3}}})
    assert any("scripts.tiers.SC2115" in p for p in rig_config.validate(cfg))
    with pytest.raises(rig_config.ConfigError):
        rig_config.merged({"scripts": {"mode": "strict"}})
