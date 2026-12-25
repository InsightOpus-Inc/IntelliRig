# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The dependency sweep: one method for every member, a record, and a gate that reads only the record."""
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

from intellirig.packs.supply_chain import runners, settings, sweep

NOW = dt.datetime(2026, 11, 29, 12, tzinfo=dt.timezone.utc)
LOCK = {"lockfileVersion": 3, "packages": {
    "": {"name": "app", "version": "1.0.0"},
    "node_modules/lodash": {"version": "4.17.20"},
    "node_modules/a/node_modules/@scope/b": {"version": "2.0.0"},
    "node_modules/linked": {"link": True, "resolved": "../linked"}}}
GHSA = {"id": "GHSA-aaaa-bbbb-cccc", "aliases": ["CVE-2021-0001"], "summary": "Command injection",
        "database_specific": {"severity": "HIGH"},
        "affected": [{"package": {"name": "lodash", "ecosystem": "npm"},
                      "ranges": [{"events": [{"introduced": "0"}, {"fixed": "4.17.21"}]}]}]}
NOFIX = {"id": "GHSA-nofx-0000-0000", "database_specific": {"severity": "CRITICAL"},
         "affected": [{"package": {"name": "@scope/b"}, "ranges": [{"events": [{"introduced": "0"}]}]}]}


def fake_osv(by_name):
    sent = []

    def fetch(url, body=None):
        if body is not None:
            sent.append(body)
            return {"results": [{"vulns": [{"id": v["id"]} for v in by_name.get(q["package"]["name"], [])]}
                                for q in body["queries"]]}
        return next(v for vs in by_name.values() for v in vs if url.endswith("/" + v["id"]))
    fetch.sent = sent
    return fetch


NETWORK = ("urllib.request", "urllib.error", "http.client", "ssl")
PROBE = """
import contextlib, io, sys
from intellirig.packs.supply_chain import sweep
for flag in sys.argv[1:]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = sweep.main([flag])
        except SystemExit as e:
            code = e.code
    print(flag, code, out.getvalue().strip().splitlines()[:1])
print("loaded", sorted(m for m in %r if m in sys.modules))
"""


def test_a4_the_gate_loads_no_network_library(repo):
    """H-24, decision 3: --check, --ready and --show run in a process that never loads the network's libraries,
    and each says what it said before. The built-in sweep, which does reach the network, still loads them."""
    root, use = repo
    use("osv-api")
    core = Path(sweep.__file__).resolve().parents[3]
    env = {**os.environ, "PYTHONPATH": str(core)}
    run = subprocess.run([sys.executable, "-c", PROBE % (NETWORK,), "--check", "--ready", "--show"],
                         cwd=root, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
    lines = run.stdout.splitlines()
    assert run.returncode == 0 and lines[-1] == "loaded []", run.stdout + run.stderr
    assert lines[0].startswith("--check ") and "dependency sweep:" in lines[0], lines
    assert lines[1].startswith("--ready ") and ("ready:" in lines[1] or "READY" in lines[1]), lines
    assert lines[2].startswith("--show ") and "dependency sweep" in lines[2], lines
    assert "import urllib.request" in Path(sweep.__file__).read_text(encoding="utf-8").split("def _http", 1)[1]


@pytest.fixture
def repo(project):
    root, set_settings, _ = project
    (root / "package-lock.json").write_text(json.dumps(LOCK))
    (root / "docs" / "records" / "plans").mkdir(parents=True)
    (root / "docs" / "history").mkdir(parents=True)
    (root / "docs" / "history" / "change-log.md").write_text("# Change log\n")

    def use(method="osv-api", **over):
        set_settings(sweep={"method": method, **over})
        return settings.load(root)[1]
    return root, use


def test_package_lock_names_come_from_the_last_node_modules_segment_and_links_are_skipped():
    assert sweep.read_package_lock(json.dumps(LOCK)) == [("npm", "@scope/b", "2.0.0"), ("npm", "lodash", "4.17.20")]


def test_version_1_lockfile_is_read_through_its_nested_dependencies():
    v1 = {"dependencies": {"a": {"version": "1.0.0", "dependencies": {"b": {"version": "2.0.0"}}}}}
    assert sweep.read_package_lock(json.dumps(v1)) == [("npm", "a", "1.0.0"), ("npm", "b", "2.0.0")]


def test_requirements_only_pinned_lines_have_a_version_and_the_rest_are_counted():
    pinned, loose = sweep.read_requirements("Flask_Login==0.6.3  # auth\nrequests>=2\n-r other.txt\n\nPyYAML[extra]==6.0.1\nuvicorn\n")
    assert pinned == [("PyPI", "flask-login", "0.6.3"), ("PyPI", "pyyaml", "6.0.1")]
    assert loose == 2


def test_built_in_sweep_sends_name_and_version_only_and_records_what_it_found(repo):
    root, use = repo
    fetch = fake_osv({"lodash": [GHSA], "@scope/b": [NOFIX]})
    path, doc = sweep.sweep(root, use(), now=NOW, fetch=fetch)
    assert path.relative_to(root).as_posix() == "docs/records/supply-chain/sweep-2026-11-29.json"
    assert fetch.sent == [{"queries": [{"package": {"ecosystem": "npm", "name": "@scope/b"}, "version": "2.0.0"},
                                       {"package": {"ecosystem": "npm", "name": "lodash"}, "version": "4.17.20"}]}]
    assert doc["method"] == "osv-api" and doc["packages"] == 2 and list(doc["lockfiles"]) == ["package-lock.json"]
    assert [(f["id"], f["severity"], f["fixed"]) for f in doc["findings"]] == [
        ("GHSA-nofx-0000-0000", "CRITICAL", []), ("GHSA-aaaa-bbbb-cccc", "HIGH", ["4.17.21"])]


def test_a_lookup_that_fails_writes_no_record(repo):
    root, use = repo

    def down(url, body=None):
        raise urllib.error.URLError("no route")
    with pytest.raises(sweep.NotSwept, match="could not be reached"):
        sweep.sweep(root, use(), now=NOW, fetch=down)
    assert sweep.latest(root, use()) is None


def test_a_lockfile_the_built_in_lookup_cannot_read_is_named_as_not_covered(repo):
    root, use = repo
    (root / "web").mkdir()
    (root / "web" / "yarn.lock").write_text("# yarn\n")
    (root / "node_modules").mkdir()
    (root / "node_modules" / "package-lock.json").write_text("{}")
    _, doc = sweep.sweep(root, use(), now=NOW, fetch=fake_osv({}))
    assert doc["not_covered"] == ["web/yarn.lock: the built-in lookup cannot read this format"]
    assert sorted(doc["lockfiles"]) == ["package-lock.json", "web/yarn.lock"]


def test_the_same_advisory_under_two_ids_is_one_finding_with_the_worse_severity():
    a = {"id": "PYSEC-1", "aliases": ["CVE-1"], "package": "x", "version": "1", "severity": "UNKNOWN", "fixed": ["2"],
         "summary": "", "ecosystem": "PyPI", "lockfile": "r.txt"}
    b = {**a, "id": "GHSA-1", "aliases": ["CVE-1"], "severity": "HIGH", "fixed": ["2", "3"], "summary": "bad"}
    (one,) = sweep.merged([a, b])
    assert (one["id"], one["aliases"], one["severity"], one["fixed"], one["summary"]) == (
        "GHSA-1", ["CVE-1", "PYSEC-1"], "HIGH", ["2", "3"], "bad")


def test_no_method_means_no_sweep_and_a_gate_that_passes_as_off(repo):
    root, use = repo
    cfg = use("off")
    with pytest.raises(sweep.NotSwept, match="no method is chosen"):
        sweep.sweep(root, cfg)
    assert sweep.problems(root, cfg) == []


def test_gate_fails_with_no_record_then_until_each_fixable_finding_is_answered(repo):
    root, use = repo
    cfg = use()
    assert "no dependency sweep is on record" in sweep.problems(root, cfg, NOW)[0]
    sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({"lodash": [GHSA], "@scope/b": [NOFIX]}))
    (owed,) = sweep.problems(root, cfg, NOW)                       # the finding with no fix asks for nothing
    assert "HIGH GHSA-aaaa-bbbb-cccc in lodash 4.17.20 has a fix (4.17.21)" in owed
    (root / "docs" / "records" / "plans" / "phase-1.0-plan.md").write_text("Takes CVE-2021-0001: lodash to 4.17.21.\n")
    assert sweep.problems(root, cfg, NOW) == []                    # answered under its alias, in a plan


def test_a_hold_needs_a_reason(repo):
    root, use = repo
    sweep.sweep(root, use(), now=NOW, fetch=fake_osv({"lodash": [GHSA]}))
    assert len(sweep.problems(root, use(holds={"GHSA-aaaa-bbbb-cccc": " "}), NOW)) == 1
    assert sweep.problems(root, use(holds={"GHSA-aaaa-bbbb-cccc": "dev-only path, never shipped"}), NOW) == []


def test_an_id_inside_a_longer_id_is_not_an_answer(repo):
    root, use = repo
    sweep.sweep(root, use(), now=NOW, fetch=fake_osv({"lodash": [GHSA]}))
    (root / "docs" / "history" / "change-log.md").write_text("see CVE-2021-00012 and GHSA-aaaa-bbbb-cccc-x\n")
    assert len(sweep.problems(root, use(), NOW)) == 1


def test_unknown_severity_with_a_fix_must_be_answered(repo):
    root, use = repo
    vague = {**GHSA, "database_specific": {}}
    sweep.sweep(root, use(), now=NOW, fetch=fake_osv({"lodash": [vague]}))
    assert "UNKNOWN GHSA-aaaa-bbbb-cccc" in sweep.problems(root, use(), NOW)[0]


def test_gate_fails_when_dependencies_changed_or_the_record_aged(repo):
    root, use = repo
    cfg = use()
    sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    assert sweep.problems(root, cfg, NOW + dt.timedelta(days=14)) == []
    assert "15 day(s) old" in sweep.problems(root, cfg, NOW + dt.timedelta(days=15))[0]
    (root / "package-lock.json").write_text(json.dumps({**LOCK, "x": 1}))
    assert "dependencies changed since the last sweep (package-lock.json)" in sweep.problems(root, cfg, NOW)[0]


def test_line_endings_do_not_change_a_lockfile_digest(repo):
    root, _ = repo
    (root / "requirements.txt").write_bytes(b"a==1\nb==2\n")
    unix = sweep.digests(root, ["requirements.txt"])
    (root / "requirements.txt").write_bytes(b"a==1\r\nb==2\r\n")
    assert sweep.digests(root, ["requirements.txt"]) == unix


def test_a_record_made_by_another_method_or_version_is_refused(repo):
    root, use = repo
    sweep.sweep(root, use(), now=NOW, fetch=fake_osv({}))
    assert "was made with 'osv-api'; this project sweeps with 'trivy'" in sweep.problems(root, use("trivy"), NOW)[0]


# ---------------------------------------------------------- scanner programs

def program(stdout, version_out, code=0):
    calls = []

    def run(cmd, **kw):
        calls.append(cmd)
        if "--version" in cmd:
            return subprocess.CompletedProcess(cmd, 0, version_out, "")
        return subprocess.CompletedProcess(cmd, code, json.dumps(stdout), "")
    run.calls = calls
    return run


TRIVY_OUT = {"Results": [{"Target": "package-lock.json", "Type": "npm", "Vulnerabilities": [
    {"VulnerabilityID": "CVE-2021-0001", "PkgName": "lodash", "InstalledVersion": "4.17.20",
     "FixedVersion": "4.17.21, 5.0.0", "Severity": "HIGH", "Title": "Command injection"}]}]}


def test_trivy_runs_on_the_folder_and_its_findings_are_recorded_with_its_version(repo):
    root, use = repo
    run = program(TRIVY_OUT, "Version: 0.58.1\n")
    _, doc = sweep.sweep(root, use("trivy", version="0.58.1"), now=NOW, run=run, which=lambda c: f"/bin/{c}")
    assert run.calls[-2][1:] == ["fs", "--scanners", "vuln", "--format", "json", "--quiet", "."]
    assert doc["tool_version"] == "0.58.1"
    assert [(f["id"], f["fixed"], f["severity"]) for f in doc["findings"]] == [("CVE-2021-0001", ["4.17.21", "5.0.0"], "HIGH")]
    assert sweep.problems(root, use("trivy", version="0.58.1"), NOW)[0].startswith("HIGH CVE-2021-0001")
    assert "made with version 0.58.1; this project's is 0.60.0" in sweep.problems(root, use("trivy", version="0.60.0"), NOW)[0]


def test_a_member_without_the_scanner_does_not_fall_back_to_another_method(repo):
    root, use = repo
    with pytest.raises(sweep.NotSwept, match="Trivy 0.58.1, which is not installed here"):
        sweep.sweep(root, use("trivy", version="0.58.1"), now=NOW, which=lambda c: None, fetch=fake_osv({}))
    assert sweep.latest(root, use("trivy")) is None


def test_a_member_on_another_version_is_told_to_move_with_the_project():
    run = program({}, "Version: 0.57.0\n")
    ok, why = runners.ready("trivy", "0.58.1", run=run, which=lambda c: f"/bin/{c}")
    assert not ok and "this machine has 0.57.0" in why and "every member moves together" in why
    assert runners.ready("osv-api", None) == (True, "Built-in lookup: nothing to install; network access to api.osv.dev")
    assert runners.ready("off", None)[0]


def test_a_scanner_that_fails_writes_no_record(repo):
    root, use = repo
    with pytest.raises(sweep.NotSwept, match="Trivy exited 2"):
        sweep.sweep(root, use("trivy"), now=NOW, run=program({}, "Version: 0.58.1", code=2), which=lambda c: c)


def test_osv_scanner_exit_1_is_an_answer_and_severity_falls_back_to_the_group_score(repo):
    root, use = repo
    out = {"results": [{"source": {"path": str(root / "package-lock.json")}, "packages": [
        {"package": {"name": "lodash", "version": "4.17.20", "ecosystem": "npm"},
         "vulnerabilities": [{**GHSA, "database_specific": {}}],
         "groups": [{"ids": ["GHSA-aaaa-bbbb-cccc"], "max_severity": "9.8"}]}]}]}
    run = program(out, "osv-scanner version: 2.1.0\n", code=1)
    _, doc = sweep.sweep(root, use("osv-scanner"), now=NOW, run=run, which=lambda c: c)
    assert doc["tool_version"] == "2.1.0" and doc["not_covered"] == []
    assert [(f["id"], f["severity"], f["lockfile"]) for f in doc["findings"]] == [
        ("GHSA-aaaa-bbbb-cccc", "CRITICAL", "package-lock.json")]


def test_settings_refuse_a_method_nobody_defined(project):
    root, set_settings, _ = project
    set_settings(sweep={"method": "grype"})
    with pytest.raises(settings.SettingsError, match="sweep.method: 'grype'"):
        settings.load(root)


def test_what_this_machine_has_is_reported_per_method():
    got = runners.found(run=program({}, "Version: 0.58.1"), which=lambda c: "/bin/trivy" if c == "trivy" else None)
    assert got["methods"] == {"osv-api": "built in", "trivy": "0.58.1", "osv-scanner": None}
    assert got["other"] == {"docker": False, "node": False, "npx": False}


# ------------------------------------------------- H-37: the record pins what git tracks, and names the rest

REQS = "requests==2.31.0\n"
STRAY = "scratch/requirements.txt"


def git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert r.returncode == 0, f"git {' '.join(args)}: {r.stdout}{r.stderr}"
    return r.stdout


@pytest.fixture
def tracked(repo):
    """`repo` as a git repository, as the report of 2026-12-24 had it: the project's lockfile committed, and a
    folder `.gitignore` ignores that holds a requirements file the project never installs."""
    root, use = repo
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "sweep-test")
    git(root, "config", "user.email", "sweep-test@example.invalid")
    (root / ".gitignore").write_text("scratch/\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "start")
    (root / "scratch").mkdir()
    (root / STRAY).write_text(REQS, encoding="utf-8")
    assert git(root, "check-ignore", STRAY).strip() == STRAY
    return root, use


def test_h37_a_lockfile_in_a_folder_git_ignores_is_named_and_not_pinned(tracked):
    """H-37 A1, decisions 3 and 4."""
    root, use = tracked
    cfg = use()
    path, doc = sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    assert list(doc["lockfiles"]) == ["package-lock.json"] and doc["not_tracked"] == [STRAY]
    assert json.loads(path.read_text(encoding="utf-8"))["not_tracked"] == [STRAY]
    shown = sweep.render(doc, cfg, root)
    assert f"not tracked by git, so not compared: {STRAY}" in shown and "across 1 lockfile(s)" in shown


def test_h37_the_gate_gives_one_answer_with_the_folder_there_gone_and_in_a_clone(tracked, tmp_path_factory):
    """H-37 A1: the checkout that holds the ignored folder, the same checkout without it, and a clone of the commit
    read the same record the same way."""
    import shutil
    root, use = tracked
    cfg = use()
    path, _ = sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    git(root, "add", path.relative_to(root).as_posix())
    git(root, "commit", "-q", "-m", "the sweep's record")
    assert sweep.problems(root, cfg, now=NOW) == []
    shutil.rmtree(root / "scratch")
    assert sweep.problems(root, cfg, now=NOW) == []
    clone = tmp_path_factory.mktemp("clone") / "project"
    git(root, "clone", "-q", str(root), str(clone))
    assert not (clone / "scratch").exists()
    assert sweep.problems(clone, settings.load(clone)[1], now=NOW) == []


def test_h37_a_new_lockfile_is_named_until_it_is_staged_and_then_compared(tracked):
    """H-37 A1, decision 4: a lockfile a person has not added yet is worth a line, and is in no commit."""
    root, use = tracked
    cfg = use()
    (root / "web").mkdir()
    (root / "web" / "requirements.txt").write_text(REQS, encoding="utf-8")
    _, doc = sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    assert doc["not_tracked"] == [STRAY, "web/requirements.txt"] and list(doc["lockfiles"]) == ["package-lock.json"]
    assert sweep.problems(root, cfg, now=NOW) == []
    git(root, "add", "web/requirements.txt")                      # staged is enough: it is what the commit will hold
    found = sweep.problems(root, cfg, now=NOW)
    assert len(found) == 1 and "dependencies changed since the last sweep (web/requirements.txt)" in found[0]
    _, doc = sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    assert sorted(doc["lockfiles"]) == ["package-lock.json", "web/requirements.txt"] and doc["not_tracked"] == [STRAY]
    assert sweep.problems(root, cfg, now=NOW) == []


def test_h37_a_tracked_lockfile_in_a_dot_folder_or_a_skipped_folder_stays_out(tracked):
    """H-37 A1, decision 6: the skip list and the dot rule apply on top, so no project's compared set grows."""
    root, use = tracked
    for folder in (".github", "build"):
        (root / folder).mkdir()
        (root / folder / "requirements.txt").write_text(REQS, encoding="utf-8")
    git(root, "add", "-f", ".github/requirements.txt", "build/requirements.txt")
    _, doc = sweep.sweep(root, use(), now=NOW, fetch=fake_osv({}))
    assert list(doc["lockfiles"]) == ["package-lock.json"] and doc["not_tracked"] == [STRAY]


def test_h37_a_record_that_pins_a_file_git_does_not_track_is_refused_with_the_instruction(tracked):
    """H-37 A1, decision 5: the record the sweep wrote before this change, which pinned the walk of the disk."""
    root, use = tracked
    cfg = use()
    path, doc = sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    before = {k: v for k, v in doc.items() if k != "not_tracked"}
    before["lockfiles"] = {**doc["lockfiles"], **sweep.digests(root, [STRAY])}
    path.write_text(json.dumps(before, indent=1) + "\n", encoding="utf-8", newline="\n")
    found = sweep.problems(root, cfg, now=NOW)
    assert len(found) == 1, found
    assert f"pins 1 file(s) git does not track ({STRAY})" in found[0] and found[0].endswith("Run `rig sweep`")
    sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))            # one sweep repairs it
    assert sweep.problems(root, cfg, now=NOW) == []


def test_h37_outside_a_git_repository_the_files_on_disk_are_the_list(repo):
    """H-37 A1, decision 7."""
    root, use = repo
    (root / "scratch").mkdir()
    (root / STRAY).write_text(REQS, encoding="utf-8")
    assert sweep.tracked(root) is None                             # the temporary folder is in no work tree
    assert sweep.lockfiles(root) == ["package-lock.json", STRAY] and sweep.not_tracked(root) == []
    _, doc = sweep.sweep(root, use(), now=NOW, fetch=fake_osv({}))
    assert sorted(doc["lockfiles"]) == ["package-lock.json", STRAY] and doc["not_tracked"] == []


def test_h37_a_repository_that_tracks_no_lockfile_is_not_swept_and_names_those_on_disk(tracked):
    """H-37 A1: nothing git tracks to pin, and the refusal says what is there and what to do."""
    root, use = tracked
    git(root, "rm", "-q", "--cached", "package-lock.json")
    with pytest.raises(sweep.NotSwept, match="that git tracks was found; on disk and not tracked: "
                                             "package-lock.json, scratch/requirements.txt. Add"):
        sweep.sweep(root, use(), now=NOW, fetch=fake_osv({}))
    assert sweep.latest(root, use()) is None


def test_h37_a_work_tree_git_cannot_list_is_not_read_as_one_that_tracks_nothing(tracked, monkeypatch):
    """H-37 A1: a failed call is not an empty answer. The sweep writes no record, and the gate says it cannot
    compare."""
    root, use = tracked
    cfg = use()
    sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    real = subprocess.run

    def run(args, **kw):
        if args[:2] == ["git", "ls-files"]:
            return subprocess.CompletedProcess(args, 128, b"", b"fatal: index file corrupt")
        return real(args, **kw)
    monkeypatch.setattr(sweep.subprocess, "run", run)
    with pytest.raises(sweep.NotSwept, match="git could not list the files it tracks: fatal: index file corrupt"):
        sweep.sweep(root, cfg, now=NOW, fetch=fake_osv({}))
    found = sweep.problems(root, cfg, now=NOW)
    assert len(found) == 1 and "index file corrupt" in found[0] and "cannot be compared" in found[0]
