# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""`rig` is the package's command: the old personal launcher is removed, and the rig the shell finds is named."""
import os

from intellirig import __version__, command

WINDOWS = os.name == "nt"


def said():
    lines = []
    return lines, lines.append


def old_launcher(folder):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "rig").write_text(f"#!/bin/sh\n# {command.MARK}\n")
    (folder / "rig.cmd").write_text(f"@echo off\r\nrem {command.MARK}\r\n")
    (folder / "rig-launcher.py").write_text(f'"""{command.MARK}: run the harness."""\n')


def a_rig(folder, prints):
    """A program named rig that prints `prints` for --version."""
    folder.mkdir(parents=True, exist_ok=True)
    if WINDOWS:
        (folder / "rig.cmd").write_text(f"@echo off\r\necho {prints}\r\n")
    else:
        (folder / "rig").write_text(f"#!/bin/sh\necho '{prints}'\n")
        (folder / "rig").chmod(0o755)


def test_the_old_launcher_is_removed_from_path_and_a_different_rig_is_left_alone(tmp_path):
    home, mine, theirs = tmp_path / "home", tmp_path / "home/.local/bin", tmp_path / "tools"
    old_launcher(mine)
    theirs.mkdir()
    (theirs / "rig").write_text("#!/bin/sh\necho someone else's rig\n")
    lines, say = said()
    gone = command.retire({"PATH": os.pathsep.join([str(theirs), str(mine)])}, home, windows=False, say=say)
    assert sorted(p.name for p in gone) == ["rig", "rig-launcher.py", "rig.cmd"] and list(mine.iterdir()) == []
    assert "someone else" in (theirs / "rig").read_text()
    assert lines == ["removed the old rig launcher, which ran a copy of the tools inside a project's tree: "
                     + ", ".join(str(p) for p in gone)]


def test_the_persons_own_bin_folders_are_cleaned_even_off_path(tmp_path):
    home = tmp_path / "home"
    old_launcher(home / "bin")
    apps = tmp_path / "AppData/Local/Microsoft/WindowsApps"
    old_launcher(apps)
    env = {"PATH": "", "LOCALAPPDATA": str(tmp_path / "AppData/Local")}
    assert len(command.retire(env, home, windows=True, say=lambda _: None)) == 6
    assert list((home / "bin").iterdir()) == [] and list(apps.iterdir()) == []


def test_with_the_switch_set_to_none_no_folder_is_touched(tmp_path):
    home = tmp_path / "home"
    old_launcher(home / ".local/bin")
    env = {"PATH": str(home / ".local/bin"), command.ENV_DIR: "-"}
    assert command.retire(env, home, windows=False, say=lambda _: None) == []
    assert len(list((home / ".local/bin").iterdir())) == 3


def test_no_launcher_is_installed_any_more():
    assert not hasattr(command, "install") and not hasattr(command, "FINDER")


def test_which_rig_the_shell_finds_is_named_with_what_the_agents_meet(tmp_path):
    base = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "PATHEXT", "COMSPEC", "WINDIR")}
    cases = {"this": f"intellirig {__version__}", "other-version": "intellirig 0.1.0", "other-program": "rig 2.0 (a deploy tool)"}
    for expected, prints in cases.items():
        folder = tmp_path / expected
        a_rig(folder, prints)
        lines, say = said()
        assert command.found({**base, "PATH": str(folder)}, say=say) == expected, lines
        assert str(folder) in lines[0]
    lines, say = said()
    assert command.found({**base, "PATH": str(tmp_path / "empty")}, say=say) == "none"
    assert "refuses every call" in lines[0] and f"uv tool install intellirig=={__version__}" in lines[0]


def test_the_old_launcher_left_on_path_is_named_as_such(tmp_path):
    folder = tmp_path / "bin"
    old_launcher(folder)
    if not WINDOWS:
        (folder / "rig").chmod(0o755)
    lines, say = said()
    env = {k: v for k, v in os.environ.items() if k.upper() in ("SYSTEMROOT", "PATHEXT", "COMSPEC", "WINDIR")}
    assert command.found({**env, "PATH": str(folder)}, say=say) == "other-program"
    assert "is the old launcher" in lines[0]
