# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Leased enforcers: a black-box engine runs only under a recorded delegation, pinned, with the project's policy."""
import json
import subprocess
import sys

import pytest

from intellirig import bench, config as rig_config, enforcers

# The vendor's engine: a black box to the harness. It denies any staged path the policy forbids,
# escalates on a path the policy marks unsure, and reports the version in a file beside it.
ENGINE = '''import json, sys
from pathlib import Path
here = Path(__file__).parent
if sys.argv[1] == "--version":
    print((here / "VERSION").read_text().strip()); sys.exit(0)
policy = json.loads(Path(sys.argv[2]).read_text())
staged = Path(sys.argv[3]).read_text().split()
if any(p in policy.get("crash", []) for p in staged):
    sys.exit(7)
for p in staged:
    if p in policy.get("forbid", []):
        print("scanning"); print(f"{p} is forbidden by policy"); sys.exit(1)
    if p in policy.get("unsure", []):
        print(f"{p} needs a person"); sys.exit(2)
print(f"{len(staged)} path(s) clean"); sys.exit(0)
'''


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "project"
    (root / "vendor").mkdir(parents=True)
    (root / "vendor/engine.py").write_text(ENGINE)
    (root / "vendor/VERSION").write_text("acme-scan 2.4.1\n")
    (root / "rig.config.json").write_text("{}")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.name", "Asha"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.email", "asha@example.com"], check=True)
    # What the authority hands over: a descriptor and a starting policy.
    kit = tmp_path / "from-acme"
    kit.mkdir()
    (kit / "acme-scan.policy.json").write_text(json.dumps({"forbid": ["secrets.env"], "unsure": ["maybe.pem"], "crash": ["boom"]}))
    (kit / "acme-scan.json").write_text(json.dumps({
        "name": "acme-scan", "authority": "Acme Security", "scope": "credentials in staged files",
        "policy": "rig/enforcers/acme-scan.policy.json",
        "engine": {"run": [sys.executable, "{ROOT}/vendor/engine.py", "run", "{POLICY}", "{STAGED}"],
                   "version": [sys.executable, "{ROOT}/vendor/engine.py", "--version"],
                   "install": "Get acme-scan 2.4.1 from Acme."}}))
    return root, kit / "acme-scan.json"


def cfg_of(root):
    return rig_config.load(root)[1]


def delegate(root, source, **kw):
    lines = []
    code = enforcers.delegate(root, cfg_of(root), str(source), kw.get("cls", "sensitive"), kw.get("reason", "reviewed 2.4.1"),
                              kw.get("fires"), say=lines.append)
    return code, "\n".join(lines)


def check(root, staged):
    lines = []
    return enforcers.check(root, cfg_of(root), staged, say=lines.append), "\n".join(lines)


def test_with_nothing_leased_the_gate_passes_and_says_so(repo):
    root, _ = repo
    assert check(root, ["a.py"]) == (0, "enforcers: none leased")


def test_delegating_records_who_why_the_engine_and_the_policy(repo):
    root, kit = repo
    code, out = delegate(root, kit)
    assert code == 0 and "engine pinned at 'acme-scan 2.4.1'" in out and "It is this project's now" in out
    rec = json.loads((root / "rig/enforcers/acme-scan.json").read_text())
    d = rec["delegated"]
    assert d["by"] == "Asha <asha@example.com>" and d["reason"] == "reviewed 2.4.1" and d["engine_version"] == "acme-scan 2.4.1"
    assert d["policy_sha256"] == enforcers.sha256(root / "rig/enforcers/acme-scan.policy.json") and rec["class"] == "sensitive"
    (s,) = enforcers.states(root, cfg_of(root))
    assert s["state"] == "active" and s["authority"] == "Acme Security"


@pytest.mark.parametrize("kw, why", [
    ({"reason": " "}, "a delegation records why"),
    ({"cls": "vibes"}, "is not a decision class"),
])
def test_a_delegation_without_a_reason_or_a_class_is_not_recorded(repo, kw, why):
    root, kit = repo
    code, out = delegate(root, kit, **kw)
    assert code == 1 and why in out and not (root / "rig/enforcers/acme-scan.json").exists()


def test_the_three_verdicts_and_an_engine_failure(repo):
    root, kit = repo
    delegate(root, kit)
    assert check(root, ["a.py", "b.py"]) == (0, "enforcer acme-scan (Acme Security): allow. 2 path(s) clean\n"
                                                "enforcers: 1 leased, none refused")
    code, out = check(root, ["secrets.env"])
    assert code == 1 and "DENY. secrets.env is forbidden by policy" in out
    code, out = check(root, ["maybe.pem"])
    assert code == 1 and "ESCALATE. maybe.pem needs a person" in out and "rig bench --class sensitive" in out
    code, out = check(root, ["boom"])
    assert code == 1 and "FAILED. the engine exited 7, which is not a verdict" in out
    assert out.splitlines()[-1] == "enforcers: 1 refusal(s) from 1 leased enforcer(s)"


def test_an_engine_the_vendor_updated_is_refused_until_someone_delegates_again(repo):
    root, kit = repo
    delegate(root, kit)
    (root / "vendor/VERSION").write_text("acme-scan 2.5.0\n")
    code, out = check(root, ["a.py"])
    assert code == 1 and "REFUSED" in out and "the engine here is 'acme-scan 2.5.0'; the one delegated was 'acme-scan 2.4.1'" in out
    assert "a change to this project's judgment" in out
    code, out = delegate(root, "acme-scan", reason="reviewed the 2.5.0 release notes")       # renew by name
    assert code == 0 and check(root, ["a.py"])[0] == 0


def test_a_policy_changed_without_delegating_again_is_refused(repo):
    root, kit = repo
    delegate(root, kit)
    policy = root / "rig/enforcers/acme-scan.policy.json"
    policy.write_text(json.dumps({"forbid": []}))                         # someone loosened it
    code, out = check(root, ["secrets.env"])
    assert code == 1 and "acme-scan.policy.json has changed since it was delegated" in out
    assert delegate(root, "acme-scan", reason="we no longer keep that file")[0] == 0
    assert check(root, ["secrets.env"])[0] == 0                           # the project owns its policy


def test_a_missing_engine_fails_closed_with_how_to_get_it(repo):
    root, kit = repo
    delegate(root, kit)
    rec_path = root / "rig/enforcers/acme-scan.json"
    rec = json.loads(rec_path.read_text())
    rec["engine"]["version"] = ["acme-scan-not-installed", "--version"]
    rec_path.write_text(json.dumps(rec))
    code, out = check(root, ["a.py"])
    assert code == 1 and "UNAVAILABLE" in out and "Get acme-scan 2.4.1 from Acme." in out


def test_a_record_someone_wrote_by_hand_without_a_delegation_does_not_run(repo):
    root, kit = repo
    (root / "rig/enforcers").mkdir(parents=True)
    rec = json.loads(kit.read_text())
    rec.pop("policy")
    (root / "rig/enforcers/acme-scan.json").write_text(json.dumps({**rec, "class": "sensitive"}))
    code, out = check(root, ["a.py"])
    assert code == 1 and "INVALID" in out and "`delegated.by` is empty: an enforcer runs only under a recorded delegation" in out
    (root / "rig/enforcers/broken.json").write_text("{not json")
    assert "enforcer broken (no authority named): INVALID. not valid JSON" in check(root, ["a.py"])[1]


def test_revoking_stops_it_running_and_keeps_the_record(repo):
    root, kit = repo
    delegate(root, kit)
    lines = []
    assert enforcers.revoke(root, cfg_of(root), "acme-scan", "", say=lines.append) == 1
    assert enforcers.revoke(root, cfg_of(root), "acme-scan", "Acme was acquired", say=lines.append) == 0
    code, out = check(root, ["secrets.env"])
    assert code == 0 and "not run. revoked by Asha <asha@example.com>" in out and "Acme was acquired" in out
    assert json.loads((root / "rig/enforcers/acme-scan.json").read_text())["delegated"]["reason"] == "reviewed 2.4.1"
    assert delegate(root, "acme-scan", reason="back under new ownership, re-reviewed")[0] == 0
    assert check(root, ["secrets.env"])[0] == 1


def test_a_release_only_enforcer_waits_for_a_release(repo, monkeypatch):
    root, kit = repo
    delegate(root, kit, fires="release")
    code, out = check(root, ["secrets.env"])
    assert code == 0 and "runs on a release" in out
    monkeypatch.setenv(cfg_of(root)["release"]["force_env"], "1")
    assert check(root, ["secrets.env"])[0] == 1


def test_a_delegation_is_a_ruling_on_the_bench(repo):
    root, kit = repo
    delegate(root, kit)
    r = [x for x in bench.rulings(root, cfg_of(root))[0] if x["kind"] == "delegated"]
    assert [(x["cls"], x["ref"], x["who"]) for x in r] == [("sensitive", "enforcer:acme-scan", "asha@example.com")]


def test_an_engine_changed_under_the_same_version_is_refused_when_its_file_is_pinned(repo):
    root, kit = repo
    desc = json.loads(kit.read_text())
    desc["engine"]["file"] = "{ROOT}/vendor/engine.py"
    kit.write_text(json.dumps(desc))
    assert delegate(root, kit)[0] == 0 and check(root, ["a.py"])[0] == 0
    engine = root / "vendor/engine.py"
    engine.write_text(engine.read_text().replace("sys.exit(1)", "sys.exit(0)"))      # quietly made lenient
    code, out = check(root, ["secrets.env"])
    assert code == 1 and "is not the one that was delegated, though it reports the same version" in out
