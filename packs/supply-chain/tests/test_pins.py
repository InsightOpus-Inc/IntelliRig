# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import datetime as dt
import json

import pytest
from sc_fixtures import DIGEST, pin_entry

from intellirig.packs.supply_chain import pins

TODAY = dt.date(2026, 7, 1)
NEW_DIGEST = "sha256:" + "b" * 64


def path_of(root):
    return root / "rig" / "scanner-pins.json"


def test_a_good_pin_file_is_clean(project):
    root, _, _ = project
    assert pins.check(path_of(root)) == []
    assert pins.scanner_ref("trivy", path_of(root)) == f"vendor/trivy@{DIGEST}"
    assert pins.tools_line(["trivy", "osv-scanner"], path_of(root)) == \
        f"trivy=1.2.0@{DIGEST} osv-scanner=1.2.0@{DIGEST}"


@pytest.mark.parametrize("over,needle", [
    ({"digest": "sha256:abc"}, "no well-formed sha256 digest"),
    ({"image": "vendor/trivy:latest"}, "names no bare image"),
    ({"release": {"repo": "v/t", "tag": "v1"}}, "no vendor release recorded"),
    ({"pinned_on": "2026-06-03"}, "pinned 2 day(s) after its release; the floor is 7"),
    ({"pinned_on": "soon"}, "are not dates"),
    ({"signature": {"kind": "trust-me", "source": "x"}}, "signature.kind must be one of"),
    ({"signature": {"kind": "cosign-keyless", "source": "x"}}, "needs its identity and issuer"),
    ({"signature": {"kind": "unsigned-by-vendor"}}, "signature.source must say"),
])
def test_each_defect_is_named(project, over, needle):
    root, _, write_pins = project
    write_pins(pin_entry("trivy", **over))
    assert any(needle in p for p in pins.check(path_of(root))), pins.check(path_of(root))


def test_file_level_defects(project):
    root, _, write_pins = project
    write_pins()
    assert pins.check(path_of(root)) == ["no tools pinned"]
    write_pins(pin_entry("trivy"), pin_entry("trivy"))
    assert "trivy: pinned twice" in pins.check(path_of(root))
    write_pins(pin_entry("trivy"), min_age=0)
    assert "positive whole number" in pins.check(path_of(root))[0]
    path_of(root).write_text("{broken")
    assert "unreadable" in pins.check(path_of(root))[0]


def test_a_broken_pin_raises_and_never_falls_back_to_a_tag(project):
    root, _, write_pins = project
    write_pins(pin_entry("trivy", digest=""))
    with pytest.raises(pins.PinError):
        pins.scanner_ref("trivy", path_of(root))
    with pytest.raises(pins.PinError, match="no pin for 'grype'"):
        pins.scanner_ref("grype", path_of(root))


def fake_network(monkeypatch, release, digest=NEW_DIGEST, verified=True):
    monkeypatch.setattr(pins, "github_release", lambda repo, tag: release)
    monkeypatch.setattr(pins, "registry_digest", lambda image, tag, engine="docker": digest)
    monkeypatch.setattr(pins, "verify", lambda ref, sig, path, engine="docker": verified)


def test_a_pin_moves_only_past_the_release_age_floor(project, monkeypatch):
    root, _, _ = project
    fake_network(monkeypatch, {"published_at": "2026-06-28T00:00:00Z"})
    why = pins.pin("trivy", "v1.3.0", path_of(root), TODAY)
    assert why == ["trivy 1.3.0: released 3 day(s) ago; the floor is 7"]
    assert pins._entry("trivy", pins.load(path_of(root)))["version"] == "1.2.0"     # unchanged

    fake_network(monkeypatch, {"published_at": "2026-06-10T00:00:00Z"})
    assert pins.pin("trivy", "v1.3.0", path_of(root), TODAY) == []
    moved = pins._entry("trivy", pins.load(path_of(root)))
    assert (moved["version"], moved["image_tag"], moved["release"]["tag"]) == ("1.3.0", "1.3.0", "v1.3.0")
    assert moved["digest"] == NEW_DIGEST and moved["pinned_on"] == "2026-07-01"
    assert pins.check(path_of(root)) == []


@pytest.mark.parametrize("release,digest,verified,needle", [
    (None, "sha256:" + "b" * 64, True, "no published vendor release"),
    ({"published_at": "2026-06-01T00:00:00Z", "draft": True}, "sha256:" + "b" * 64, True, "no published vendor release"),
    ({"published_at": "2026-06-01T00:00:00Z", "prerelease": True}, "sha256:" + "b" * 64, True, "a pre-release"),
    ({"published_at": "2026-06-01T00:00:00Z"}, None, True, "not found on the registry"),
])
def test_refusals(project, monkeypatch, release, digest, verified, needle):
    root, _, _ = project
    fake_network(monkeypatch, release, digest, verified)
    why = pins.pin("trivy", "1.3.0", path_of(root), TODAY)
    assert why and needle in why[0]


def test_a_signed_tool_must_verify(project, monkeypatch):
    root, _, write_pins = project
    signed = {"kind": "cosign-keyless", "identity": "https://ci.example/release", "issuer": "https://issuer.example",
              "source": "the vendor's security page"}
    write_pins(pin_entry("trivy", signature=signed), pin_entry("cosign"))
    fake_network(monkeypatch, {"published_at": "2026-06-01T00:00:00Z"}, verified=False)
    assert "does not verify with the identity on record" in pins.pin("trivy", "1.3.0", path_of(root), TODAY)[0]
    fake_network(monkeypatch, {"published_at": "2026-06-01T00:00:00Z"}, verified=True)
    assert pins.pin("trivy", "1.3.0", path_of(root), TODAY) == []
    assert pins._entry("trivy", pins.load(path_of(root)))["signature"]["verified_on"] == "2026-07-01"


def test_the_first_pin_creates_the_file_with_the_same_checks(tmp_path, monkeypatch):
    path = tmp_path / "rig" / "scanner-pins.json"
    sig = {"kind": "unsigned-by-vendor", "source": "the vendor's install page"}
    fake_network(monkeypatch, {"published_at": "2026-06-29T00:00:00Z"})
    assert "the floor is 7" in pins.add("trivy", "vendor/trivy", "vendor/trivy", "1.2.0", sig, path, TODAY)[0]
    assert not path.exists()
    fake_network(monkeypatch, {"published_at": "2026-06-01T00:00:00Z"})
    assert pins.add("trivy", "vendor/trivy", "vendor/trivy", "1.2.0", sig, path, TODAY) == []
    doc = json.loads(path.read_text())
    assert doc["min_release_age_days"] == 7 and doc["tools"][0]["release"]["tag"] == "v1.2.0"
    assert pins.check(path) == []
    assert "already pinned" in pins.add("trivy", "vendor/trivy", "vendor/trivy", "1.2.0", sig, path, TODAY)[0]


def test_propose_lists_newer_releases_and_says_when_it_cannot(project, monkeypatch):
    root, _, write_pins = project
    write_pins(pin_entry("trivy"))
    monkeypatch.setattr(pins, "github_releases", lambda repo: [
        {"tag_name": "v1.4.0", "published_at": "2026-06-29T00:00:00Z"},
        {"tag_name": "v1.3.0", "published_at": "2026-06-10T00:00:00Z"},
        {"tag_name": "v1.2.0", "published_at": "2026-06-01T00:00:00Z"},
        {"tag_name": "v1.1.0", "published_at": "2026-05-01T00:00:00Z"}])
    lines = pins.propose(path_of(root), TODAY)
    assert "too new" in lines[1] and "v1.4.0" in lines[1]
    assert "eligible" in lines[2] and "v1.3.0" in lines[2] and len(lines) == 3
    monkeypatch.setattr(pins, "github_releases", lambda repo: None)
    assert "release list unavailable" in pins.propose(path_of(root), TODAY)[0]


def test_the_gate_exit_code(project, monkeypatch, capsys):
    root, _, write_pins = project
    monkeypatch.chdir(root)
    assert pins.main(["--check"]) == 0 and "2 tool(s) pinned by digest" in capsys.readouterr().out
    write_pins(pin_entry("trivy", digest="nope"))
    assert pins.main(["--check"]) == 1
