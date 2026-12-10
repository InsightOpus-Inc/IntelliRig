# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-18, decision 13 (D-H-17-2): a config the running IntelliRig cannot read is a message, never a traceback."""
import os
import subprocess
import sys
from pathlib import Path

from intellirig import __version__

CORE = Path(__file__).resolve().parents[1]


def rig(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONPATH": str(CORE)}
    env.pop("RIG_JUDGE_COMMITTED", None)
    return subprocess.run([sys.executable, "-m", "intellirig", *args], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, stdin=subprocess.DEVNULL)


def test_a_key_from_a_newer_intellirig_is_named_with_what_to_install(repo):
    (repo / "rig.config.json").write_text('{"requires": "intellirig==9.9.9", "memory": {"from_the_future": 1}}\n',
                                          encoding="utf-8")
    r = rig(repo, "status")
    said = r.stdout + r.stderr
    assert r.returncode == 1 and "Traceback" not in said
    assert "`memory.from_the_future`" in said and f"IntelliRig {__version__}" in said
    assert "intellirig==9.9.9" in said and "python core/intellirig" not in said


def test_in_intellirigs_own_clone_the_message_says_to_run_the_source(repo):
    (repo / "core" / "intellirig").mkdir(parents=True)
    (repo / "core" / "intellirig" / "__main__.py").write_text("")
    (repo / "rig.config.json").write_text('{"memory": {"from_the_future": 1}}\n', encoding="utf-8")
    r = rig(repo, "regen")
    said = r.stdout + r.stderr
    assert r.returncode == 1 and "Traceback" not in said
    assert "rig regen:" in said and "python core/intellirig regen" in said


def test_a_config_that_is_not_json_names_the_file(repo):
    (repo / "rig.config.json").write_text("{broken\n", encoding="utf-8")
    r = rig(repo, "status")
    said = r.stdout + r.stderr
    assert r.returncode == 1 and "Traceback" not in said
    assert "rig.config.json cannot be read" in said and "not valid JSON" in said


def test_an_unknown_key_is_still_refused_not_skipped(repo):
    """The message replaces the traceback; it does not let the old reader run on a config it cannot read."""
    (repo / "rig.config.json").write_text('{"memory": {"from_the_future": 1}}\n', encoding="utf-8")
    r = rig(repo, "verify")
    assert r.returncode == 1 and "from_the_future" in r.stdout + r.stderr
