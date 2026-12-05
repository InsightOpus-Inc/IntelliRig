# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Every test runs against a project laid out the way `rig init` leaves one for Cursor: data only.
The guard runs from the package, with the environment `rig guard cursor` sets."""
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

from intellirig import surface as rig_surface                    # noqa: E402


def install(repo: Path) -> Path:
    (repo / ".cursor").mkdir(parents=True)
    shutil.copy(ADAPTER / "hooks.example.json", repo / ".cursor" / "hooks.json")
    (repo / "rig").mkdir()
    shutil.copy(ROOT / "seeds" / "guard" / "rules.json", repo / "rig" / "guard-rules.json")
    (repo / ".githooks").mkdir()
    shutil.copy(ROOT / "core" / "hooks" / "fast-gates.txt", repo / ".githooks" / "fast-gates.txt")
    (repo / "rig.config.json").write_text("{}")
    base = json.loads((ROOT / "core" / "surface.example.json").read_text())
    frag = json.loads((ADAPTER / "surface.fragment.json").read_text())
    (repo / "rig" / "surface.json").write_text(json.dumps(rig_surface.merge(base, frag), indent=2))
    for args in (["init", "-q"], ["config", "user.name", "t"], ["config", "user.email", "t@example.com"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    return repo


@pytest.fixture(autouse=True)
def project(tmp_path, monkeypatch):
    """The guard modules are imported fresh, after the environment points them at this project."""
    repo = install(tmp_path / "repo")
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    for key, value in {"RIG_PROJECT_DIR": repo, "RIG_CORE_DIR": ROOT / "core",
                       "RIG_GUARD_REGISTRY": repo / "rig" / "guard-rules.json",
                       "RIG_GUARD_TRACE": repo / "rig" / "reports" / "guard.trace"}.items():
        monkeypatch.setenv(key, str(value))
    for name in ("cursor_guard", "rig_guard"):
        sys.modules.pop(name, None)
    monkeypatch.syspath_prepend(str(SHARED))
    monkeypatch.syspath_prepend(str(ADAPTER))
    yield repo
    for name in ("cursor_guard", "rig_guard"):
        sys.modules.pop(name, None)
