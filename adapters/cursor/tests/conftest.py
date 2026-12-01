# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Every test runs against a project laid out the way bootstrap leaves one for Cursor."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ADAPTER = Path(__file__).resolve().parents[1]
ROOT = ADAPTER.parents[1]
SHARED = ROOT / "adapters" / "claude-code"
sys.path[:0] = [str(ROOT / "core")]

from rig import surface as rig_surface                    # noqa: E402

SHARED_FILES = ("rig_guard.py", "guard-rules.json", "guard_lint.py")


def install(repo: Path) -> Path:
    hooks = repo / ".cursor" / "hooks"
    hooks.mkdir(parents=True)
    for name in SHARED_FILES:
        shutil.copy(SHARED / name, hooks / name)
    shutil.copy(ADAPTER / "cursor_guard.py", hooks / "cursor_guard.py")
    shutil.copy(ADAPTER / "hooks.example.json", repo / ".cursor" / "hooks.json")
    shutil.copytree(ROOT / "core" / "rig", repo / "rig" / "tools" / "rig")
    (repo / ".githooks").mkdir()
    for name in ("pre-commit", "fast-gates.txt"):
        shutil.copy(ROOT / "core" / "hooks" / name, repo / ".githooks" / name)
    with (repo / ".githooks" / "fast-gates.txt").open("a") as f:
        f.write("python .cursor/hooks/guard_lint.py\n")
    (repo / "rig.config.json").write_text(json.dumps({"registry": {"guard_rules": ".cursor/hooks/guard-rules.json"}}))
    base = json.loads((ROOT / "core" / "surface.example.json").read_text())
    frag = json.loads((ADAPTER / "surface.fragment.json").read_text())
    (repo / "rig" / "surface.json").write_text(json.dumps(rig_surface.merge(base, frag), indent=2))
    for args in (["init", "-q"], ["config", "user.name", "t"], ["config", "user.email", "t@example.com"],
                 ["config", "core.hooksPath", ".githooks"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    return repo


@pytest.fixture(autouse=True)
def project(tmp_path, monkeypatch):
    """The guard is imported from the INSTALLED copy, so paths resolve as they do in a session."""
    repo = install(tmp_path / "repo")
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    for name in ("cursor_guard", "rig_guard"):
        sys.modules.pop(name, None)
    monkeypatch.syspath_prepend(str(repo / ".cursor" / "hooks"))
    yield repo
    for name in ("cursor_guard", "rig_guard"):
        sys.modules.pop(name, None)
