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

from intellirig import surface as rig_surface                    # noqa: E402

def install(repo: Path) -> Path:
    """The files `rig init` writes for Claude Code: data only. The guard's code runs from the package."""
    (repo / ".claude").mkdir(parents=True)
    shutil.copy(ADAPTER / "settings.example.json", repo / ".claude" / "settings.json")
    (repo / "rig").mkdir()
    shutil.copy(ADAPTER.parents[1] / "seeds" / "guard" / "rules.json", repo / "rig" / "guard-rules.json")
    (repo / ".githooks").mkdir()
    shutil.copy(ROOT / "core" / "hooks" / "fast-gates.txt", repo / ".githooks" / "fast-gates.txt")
    (repo / "rig.config.json").write_text("{}")
    base = json.loads((ROOT / "core" / "surface.example.json").read_text())
    frag = json.loads((ADAPTER / "surface.fragment.json").read_text())
    (repo / "rig" / "surface.json").write_text(json.dumps(rig_surface.merge(base, frag), indent=2))
    for args in (["init", "-q"], ["config", "user.name", "t"], ["config", "user.email", "t@example.com"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    return repo


def package_env(repo: Path) -> dict:
    """What `rig guard` sets before it hands over to an adapter: the project, its registry, the package's core."""
    return {"RIG_PROJECT_DIR": str(repo), "RIG_CORE_DIR": str(ROOT / "core"),
            "RIG_GUARD_REGISTRY": str(repo / "rig" / "guard-rules.json"),
            "RIG_GUARD_TRACE": str(repo / "rig" / "reports" / "guard.trace")}


@pytest.fixture(autouse=True)
def project(tmp_path, monkeypatch):
    repo = install(tmp_path / "repo")
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(repo))
    monkeypatch.setenv("RIG_CORE_DIR", str(ROOT / "core"))
    return repo
