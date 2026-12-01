# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json
import subprocess
import sys
from pathlib import Path

import pytest

CORE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CORE))


class Repo(type(Path())):
    """A scratch repository path with two helpers."""

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self, check=True, capture_output=True)

    def configure(self, **over):
        (self / "rig.config.json").write_text(json.dumps(over), encoding="utf-8")


@pytest.fixture
def repo(tmp_path):
    """A scratch git repository laid out the way bootstrap leaves one."""
    r = Repo(tmp_path)
    r.git("init", "-q")
    r.git("config", "user.email", "t@example.com")
    r.git("config", "user.name", "t")
    (r / ".githooks").mkdir()
    (r / "rig" / "rules").mkdir(parents=True)
    r.configure()
    return r
