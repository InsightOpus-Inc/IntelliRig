# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json
import sys
from pathlib import Path

import pytest

PACK = Path(__file__).resolve().parents[1]
CORE = PACK.parents[1] / "core"
sys.path[:0] = [str(PACK), str(CORE)]

from sc_fixtures import DIGEST, pin_entry  # noqa: E402,F401


@pytest.fixture
def project(tmp_path):
    """A repository root with a harness config and a pin file for both scanners."""
    (tmp_path / "rig.config.json").write_text("{}")
    (tmp_path / "rig").mkdir()

    def settings(**over):
        (tmp_path / "rig" / "supply-chain.json").write_text(json.dumps(over))

    def pins(*tools, min_age=7):
        (tmp_path / "rig" / "scanner-pins.json").write_text(
            json.dumps({"min_release_age_days": min_age, "tools": list(tools)}))

    tmp_path_settings, tmp_path_pins = settings, pins
    settings(images={"api": "proj-api:{tag}", "web": "proj-web:{tag}"})
    pins(pin_entry("trivy"), pin_entry("osv-scanner"))
    return tmp_path, tmp_path_settings, tmp_path_pins
