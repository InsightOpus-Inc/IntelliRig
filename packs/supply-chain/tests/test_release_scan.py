# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json
import subprocess

import pytest
from sc_fixtures import pin_entry

from intellirig.packs.supply_chain import release_scan as rs, settings


def finding(vid, sev, fixed="", pkg="libx"):
    return {"VulnerabilityID": vid, "PkgName": pkg, "InstalledVersion": "1.0", "FixedVersion": fixed, "Severity": sev}


class FakeEngine(rs.Scanner):
    """Answers the engine's commands from a table of image -> findings."""

    def __init__(self, root, cfg, images, lock=None, engine_up=True):
        super().__init__(root, cfg)
        self.images, self.lock, self.engine_up, self.calls = images, lock, engine_up, []

    native = {}                                             # service -> unowned native files, or None

    def native_files(self, svc, ref):
        return self.native[svc]

    def run(self, *args):
        self.calls.append(args)
        if not self.engine_up:
            return None
        done = lambda code, out="": subprocess.CompletedProcess(args, code, out, "")   # noqa: E731
        if args[:2] == ("image", "inspect"):
            return done(0, "sha256:0123456789abcdef") if args[2] in self.images else done(1)
        if args[0] == "pull":
            return done(0 if args[2] in self.images else 1)
        if args[0] == "run" and "image" in args:
            ref = args[-1]
            assert any("@sha256:" in a for a in args), "the scanner must run by digest"
            return done(0, json.dumps({"Results": [{"Target": ref, "Vulnerabilities": self.images[ref]}]}))
        if args[0] == "run":                                # the lockfile scan
            return done(0, json.dumps(self.lock)) if self.lock is not None else done(0, "not json")
        return done(1)


def run(project, images, baseline=None, lock=None, **kw):
    root, _, _ = project
    cfg = settings.load(root)[1]
    eng = FakeEngine(root, cfg, images, lock if lock is not None else {"results": []},
                     kw.pop("engine_up", True))
    verdict, path = rs.scan(root, cfg, "owner", "2.0", baseline, scanner=eng,
                            now="2026-07-01T00:00:00Z", echo=lambda *_: None, **kw)
    return verdict, path.read_text(), eng


CLEAN = {"proj-api:2.0": [], "proj-web:2.0": []}


def test_clean_images_pass_and_the_record_names_the_scanner_builds(project):
    verdict, record, _ = run(project, CLEAN)
    block = rs.parse_block(record)
    assert verdict == "PASS" and block["verdict"] == "PASS"
    assert block["findings"] == {"api": (0, 0, 0), "web": (0, 0, 0)}
    assert block["tools"].startswith("trivy=1.2.0@sha256:") and "osv-scanner=1.2.0@sha256:" in block["tools"]
    assert "- 2026-07-01T00:00:00Z PASS" in record


def test_a_fixable_finding_at_a_blocking_severity_stops_the_release(project):
    images = {**CLEAN, "proj-api:2.0": [finding("CVE-1", "HIGH", fixed="1.1"), finding("CVE-2", "LOW", fixed="1.1")]}
    verdict, record, _ = run(project, images)
    assert verdict == "STOPPED"
    assert "| api | libx | 1.0 | 1.1 | CVE-1 | fixable HIGH |" in record
    assert "CVE-2 | fixable" not in record                       # LOW never stops a release


def test_an_unfixable_finding_already_live_does_not_stop_but_a_new_critical_does(project):
    live = [finding("CVE-OLD", "CRITICAL")]
    images = {**CLEAN, "proj-api:2.0": live, "proj-api:1.9": live, "proj-web:1.9": []}
    assert run(project, images, baseline="1.9")[0] == "PASS"
    images["proj-api:2.0"] = live + [finding("CVE-NEW", "CRITICAL")]
    verdict, record, _ = run(project, images, baseline="1.9")
    assert verdict == "STOPPED" and "CVE-NEW | CRITICAL not in the live image" in record
    assert "CVE-OLD | CRITICAL" not in record


def test_without_a_baseline_the_record_says_what_could_not_be_told(project):
    images = {**CLEAN, "proj-api:2.0": [finding("CVE-X", "CRITICAL")]}
    verdict, record, _ = run(project, images)
    assert verdict == "PASS"
    assert "no baseline image (none given); the fixable rule alone applied" in record


def test_a_missing_image_is_not_scanned_never_a_pass(project):
    verdict, record, _ = run(project, {"proj-api:2.0": []})
    assert verdict == "NOT_SCANNED" and "NOT SCANNED: web" in record


def test_no_engine_is_not_scanned(project):
    assert run(project, CLEAN, engine_up=False)[0] == "NOT_SCANNED"


def test_a_broken_pin_file_is_not_scanned_and_no_scanner_runs_by_tag(project):
    root, _, write_pins = project
    write_pins(pin_entry("trivy", digest="sha256:short"), pin_entry("osv-scanner"))
    verdict, record, eng = run(project, CLEAN)
    assert verdict == "NOT_SCANNED" and "scanner pin: pin for 'trivy' has no well-formed" in record
    assert not [c for c in eng.calls if c[0] == "run"]


def test_no_images_configured_is_not_scanned(project):
    root, write_settings, _ = project
    write_settings(images={})
    assert run(project, {})[0] == "NOT_SCANNED"


def test_an_override_is_recorded_with_its_reason_and_history_accumulates(project):
    images = {**CLEAN, "proj-api:2.0": [finding("CVE-1", "HIGH", fixed="1.1")]}
    assert run(project, images)[0] == "STOPPED"
    verdict, record, _ = run(project, images, override="vendor fix is itself broken;\nshipping the hotfix")
    block = rs.parse_block(record)
    assert verdict == "OVERRIDDEN" and block["reason"] == "vendor fix is itself broken; shipping the hotfix"
    assert record.count("\n- 2026-07-01T00:00:00Z") == 2 and ", 1 showstopper(s)" in record


def test_exemptions_and_non_blocking_findings_are_written_for_the_owner(project):
    root, write_settings, _ = project
    write_settings(images={"api": "proj-api:{tag}", "model": "proj-model:{tag}"},
                   exempt={"model": "vendor runtime, not our code"}, blocking_fixable=["CRITICAL"])
    lock = {"results": [{"source": {"path": "/src/requirements.txt"}, "packages": [
        {"package": {"name": "liby", "version": "2.0"}, "groups": [{"ids": ["GHSA-1", "PYSEC-1"]}]}]}]}
    images = {"proj-api:2.0": [finding("CVE-5", "HIGH", fixed="1.1")]}
    verdict, record, _ = run(project, images, lock=lock)
    block = rs.parse_block(record)
    assert verdict == "PASS" and block["lockfiles"] == "1"
    assert "`model` not scanned: vendor runtime, not our code" in record
    assert "| libx | 1.0 | 1.1 | HIGH | CVE-5 | api | `blocked_by:owner` |" in record
    assert "| liby | 2.0 | - | - | GHSA-1, PYSEC-1 | requirements.txt |" in record


def test_a_lockfile_scan_that_did_not_run_is_said_so(project):
    root, _, _ = project
    cfg = settings.load(root)[1]
    eng = FakeEngine(root, cfg, CLEAN, lock=None)
    _, path = rs.scan(root, cfg, "owner", "2.0", scanner=eng, now="2026-07-01T00:00:00Z", echo=lambda *_: None)
    record = path.read_text()
    assert rs.parse_block(record)["lockfiles"] == "not-run"
    assert "what the repository declares was NOT checked" in record


def test_a_block_quoted_twice_is_not_a_record():
    one = "```supply-chain\nverdict: PASS\nfindings: api=1/0/0\n```\n"
    assert rs.parse_block(one)["verdict"] == "PASS"
    assert rs.parse_block(one + "prose\n" + one) is None
    assert rs.parse_block("the block says verdict: PASS") is None


def test_exit_codes(project, monkeypatch, capsys):
    root, _, _ = project
    monkeypatch.chdir(root)
    monkeypatch.setattr(rs, "scan", lambda *a, **k: ("STOPPED", root / "x"))
    assert rs.main(["--tag", "2.0"]) == 2
    assert rs.main(["--tag", "2.0", "--report-only"]) == 0
    monkeypatch.setattr(rs, "scan", lambda *a, **k: ("NOT_SCANNED", root / "x"))
    assert rs.main(["--tag", "2.0"]) == 3
    assert rs.main(["--tag", "../x"]) == 3


def test_settings_refuse_unknown_keys(project):
    root, write_settings, _ = project
    write_settings(imagez={})
    with pytest.raises(settings.SettingsError, match="unknown key 'imagez'"):
        settings.load(root)
    write_settings(blocking_fixable=["SEVERE"])
    with pytest.raises(settings.SettingsError, match="'SEVERE' is not one of"):
        settings.load(root)


# ------------------------------------------------- native code, holds, re-rating

def test_an_undeclared_native_file_stops_the_release_and_a_failed_inventory_is_not_scanned(project, monkeypatch):
    root, configure, _ = project
    configure(images={"api": "proj-api:{tag}"}, native={"dockerfiles": {"api": "Dockerfile"}})
    (root / "rig/unpackaged-components.json").write_text(json.dumps({"components": [
        {"name": "libbuilt", "images": ["api"], "paths": ["/usr/local/lib/libbuilt.so*"]},
        {"name": "libgone", "images": ["api"], "paths": ["/usr/local/lib/libgone.so*"]}]}))
    monkeypatch.setattr(FakeEngine, "native", {"api": ["/usr/local/lib/libbuilt.so.1"]})
    verdict, text, _ = run(project, {"proj-api:2.0": []})
    assert verdict == "PASS" and "1 unowned native file(s) beyond the base; 1 declared, 0 undeclared" in text
    assert "| libgone | - | - | - | STALE-DECLARATION | api |" in text            # proposed, not a stop

    monkeypatch.setattr(FakeEngine, "native", {"api": ["/opt/tool", "/usr/local/lib/libbuilt.so.1"]})
    verdict, text, _ = run(project, {"proj-api:2.0": []})
    assert verdict == "STOPPED" and "| api | /opt/tool | - | - | UNDECLARED |" in text and "**undeclared** `/opt/tool`" in text

    monkeypatch.setattr(FakeEngine, "native", {"api": None})
    verdict, text, _ = run(project, {"proj-api:2.0": []})
    assert verdict == "NOT_SCANNED" and "NOT SCANNED: api-native" in text


def test_a_package_already_decided_is_not_proposed_again(project):
    root, _, _ = project
    (root / "requirements.txt").write_text("heldlib==1.0  # hold: 2.x drops our platform\n")
    images = {"proj-api:2.0": [finding("CVE-1", "LOW", fixed="1.1", pkg="heldlib"), finding("CVE-2", "LOW", fixed="1.1", pkg="otherlib")],
              "proj-web:2.0": []}
    verdict, text, _ = run(project, images)
    assert verdict == "PASS" and "| otherlib | 1.0 | 1.1 | LOW | CVE-2 |" in text and "| heldlib |" not in text
    assert "not proposed again, already decided by a manifest hold or an open deferral: heldlib" in text


def test_the_baseline_releases_proposals_are_re_rated(project):
    root, _, _ = project
    earlier = {"proj-api:1.0": [finding("TEMP-1", "UNKNOWN", pkg="libpcre"), finding("CVE-7", "LOW", fixed="1.1", pkg="gone"),
                                finding("CVE-8", "LOW", fixed="1.1", pkg="same")], "proj-web:1.0": []}
    cfg = settings.load(root)[1]
    rs.scan(root, cfg, "owner", "1.0", None, scanner=FakeEngine(root, cfg, earlier, {"results": []}),
            now="2026-06-01T00:00:00Z", echo=lambda *_: None)
    rows = rs.previous_proposals(root / "docs/records/supply-chain/release-1.0-scan.md")
    assert [(r["pkg"], r["severity"], r["ids"]) for r in rows] == [("gone", "LOW", ["CVE-7"]), ("same", "LOW", ["CVE-8"])]

    # No baseline was given for 1.0, so an unfixable finding was not proposed. Propose it by hand-free means:
    lines = rs.rerate([{"pkg": "libpcre", "installed": "1.0", "fixed": "-", "severity": "UNKNOWN", "ids": ["TEMP-1"]}, *rows],
                      [{"id": "CVE-2026-1", "pkg": "libpcre", "installed": "1.0", "fixed": "1.2", "severity": "HIGH"},
                       {"id": "CVE-8", "pkg": "same", "installed": "1.0", "fixed": "1.1", "severity": "LOW"}])
    assert lines == ["- `libpcre` 1.0 (TEMP-1): severity UNKNOWN -> **HIGH**; a fix is now available (1.2)",    # a new id, same package
                     "- `gone` 1.0 (CVE-7): **no longer present** in this scan; the evidence a deferral closes on"]

    now = {**earlier, "proj-api:2.0": [finding("CVE-8", "MEDIUM", pkg="same")], "proj-web:2.0": []}
    verdict, text, _ = run(project, now, baseline="1.0")
    assert "## Re-rated since 1.0" in text and "The 2 proposal(s) of the baseline release" in text
    assert "- `same` 1.0 (CVE-8): severity LOW -> **MEDIUM**" in text and "`gone` 1.0 (CVE-7): **no longer present**" in text
