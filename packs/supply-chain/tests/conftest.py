import json
import sys
from pathlib import Path

import pytest

PACK = Path(__file__).resolve().parents[1]
CORE = PACK.parents[1] / "core"
sys.path[:0] = [str(PACK), str(CORE)]

DIGEST = "sha256:" + "a" * 64


def pin_entry(name, **over):
    entry = {"name": name, "image": f"vendor/{name}", "version": "1.2.0", "image_tag": "1.2.0",
             "digest": DIGEST, "pinned_on": "2026-06-20",
             "release": {"repo": f"vendor/{name}", "tag": "v1.2.0", "published_at": "2026-06-01T00:00:00Z"},
             "signature": {"kind": "unsigned-by-vendor", "source": "the vendor's install page"}}
    entry.update(over)
    return entry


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
