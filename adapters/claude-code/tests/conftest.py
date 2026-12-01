# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Every guard test runs against a project laid out the way bootstrap leaves one."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ADAPTER = Path(__file__).resolve().parents[1]
ROOT = ADAPTER.parents[1]
sys.path[:0] = [str(ADAPTER), str(ROOT / "core")]

from rig import surface as rig_surface                    # noqa: E402

GUARD_FILES = ("rig_guard.py", "guard-rules.json", "guard_lint.py", "transcripts.py")


def install(repo: Path) -> Path:
    hooks = repo / ".claude" / "hooks"
    hooks.mkdir(parents=True)
    for name in GUARD_FILES:
        shutil.copy(ADAPTER / name, hooks / name)
    shutil.copy(ADAPTER / "settings.example.json", repo / ".claude" / "settings.json")
    shutil.copytree(ROOT / "core" / "rig", repo / "rig" / "tools" / "rig")
    (repo / ".githooks").mkdir()
    for name in ("pre-commit", "fast-gates.txt"):
        shutil.copy(ROOT / "core" / "hooks" / name, repo / ".githooks" / name)
    (repo / "rig.config.json").write_text("{}")
    base = json.loads((ROOT / "core" / "surface.example.json").read_text())
    frag = json.loads((ADAPTER / "surface.fragment.json").read_text())
    (repo / "rig" / "surface.json").write_text(json.dumps(rig_surface.merge(base, frag), indent=2))
    for args in (["init", "-q"], ["config", "user.name", "t"], ["config", "user.email", "t@example.com"],
                 ["config", "core.hooksPath", ".githooks"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    return repo


@pytest.fixture(autouse=True)
def project(tmp_path, monkeypatch):
    repo = install(tmp_path / "repo")
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(repo))
    return repo
