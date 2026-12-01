# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The rig command: installed where the shell already looks, never over someone else's program."""
import os

from rig import command


def said():
    lines = []
    return lines, lines.append


def test_it_goes_in_a_folder_of_the_persons_that_is_already_on_path(tmp_path):
    home = tmp_path / "home"
    (home / "bin").mkdir(parents=True)
    env = {"PATH": os.pathsep.join(["/usr/bin", str(home / "bin")])}
    lines, say = said()
    assert command.install(env, home, windows=False, say=say) == 0
    assert (home / "bin/rig").read_text().startswith("#!/bin/sh") and os.access(home / "bin/rig", os.X_OK)
    assert command.MARK in (home / "bin/rig-launcher.py").read_text() and not (home / "bin/rig.cmd").exists()
    assert lines[0] == f"installed the rig command in {home / 'bin'}" and "rig status" in lines[1]


def test_with_no_such_folder_on_path_it_says_the_line_to_add_and_edits_nothing(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    lines, say = said()
    assert command.install({"PATH": "/usr/bin"}, home, windows=False, say=say) == 0
    assert (home / ".local/bin/rig").is_file()
    assert "your PATH does not include that folder" in lines[1] and f'export PATH="{home / ".local" / "bin"}:$PATH"' in lines[1]
    assert [p.name for p in home.iterdir()] == [".local"]                # no shell profile was written


def test_on_windows_it_writes_a_cmd_with_windows_line_endings_and_a_sh_for_git_bash(tmp_path):
    home, apps = tmp_path / "home", tmp_path / "AppData/Local/Microsoft/WindowsApps"
    home.mkdir()
    apps.mkdir(parents=True)
    env = {"PATH": str(apps), "LOCALAPPDATA": str(tmp_path / "AppData/Local")}
    assert command.install(env, home, windows=True, say=lambda _: None) == 0
    raw = (apps / "rig.cmd").read_bytes()
    assert raw.startswith(b"@echo off\r\n") and b"1>nul 2>nul" in raw and b"/dev/null" not in raw
    assert raw.rstrip().endswith(b"exit /b 127") and b"exit /b %ERRORLEVEL%" in raw      # the tool's exit code is passed on
    assert b"%~dp0rig-launcher.py" in raw and b"\r\n" not in (apps / "rig").read_bytes()


def test_a_different_program_named_rig_is_left_alone(tmp_path):
    home = tmp_path / "home"
    (home / "bin").mkdir(parents=True)
    (home / "bin/rig").write_text("#!/bin/sh\necho someone else's rig\n")
    lines, say = said()
    assert command.install({"PATH": str(home / "bin")}, home, windows=False, say=say) == 1
    assert "is a different program, and it was left alone" in lines[0] and "python rig/tools/rig <tool>" in lines[0]
    assert "someone else" in (home / "bin/rig").read_text() and not (home / "bin/rig-launcher.py").exists()


def test_it_can_be_refreshed_found_and_removed(tmp_path):
    home = tmp_path / "home"
    (home / "bin").mkdir(parents=True)
    env = {"PATH": str(home / "bin")}
    assert command.where(env, home, False, say=lambda _: None) == 1
    assert command.install(env, home, False, say=lambda _: None) == 0
    assert command.install(env, home, False, say=lambda _: None) == 0     # over its own files
    lines, say = said()
    assert command.where(env, home, False, say=say) == 0 and "your shell looks there" in lines[0]
    assert command.remove(env, home, False, say=lambda _: None) == 0
    assert list((home / "bin").iterdir()) == []


def test_it_can_be_switched_off(tmp_path):
    lines, say = said()
    assert command.install({"PATH": "", command.ENV_DIR: "-"}, tmp_path, False, say=say) == 0
    assert "was not installed" in lines[0] and list(tmp_path.iterdir()) == []
