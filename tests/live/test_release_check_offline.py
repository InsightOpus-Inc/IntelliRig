# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The release check of section E, with GitHub replaced by a list of runs (rows A8 and A18)."""
import json
import subprocess

import pytest

import release_check
import run_log


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "t@example.invalid")
    git(tmp_path, "config", "user.name", "t")
    (tmp_path / ".gitignore").write_text("rig/reports/\n")
    (tmp_path / "src.py").write_text("x = 1\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "work")
    return tmp_path


def tier3_report(root, commit, status="passed", dirty=False, started="2026-12-07T20:27:05+00:00"):
    """A tier-3 report in the shape tests/live/agent.py writes."""
    path = root / "rig/reports" / run_log.tier3_report_name(commit, started)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "tier": 3, "commit": commit, "dirty": dirty, "started": started, "status": status,
        "claude_code": "2.1.284 (Claude Code)", "credentials_in_environment": [], "models": ["m"], "cost_usd": 0.1,
        "seconds": 10, "scenarios": [{"scenario": "a01-x", "status": status, "sessions": [{"session_id": "s1"}]},
                                     {"scenario": "a02-y", "status": "passed", "sessions": []}]}))
    return path


def tier3(root, commit, **kw):
    """A tier-3 run, reported and logged, as agent.py does."""
    path = tier3_report(root, commit, **kw)
    run_log.append(run_log.from_tier3(path, root), root)
    return path


def runs(*conclusions):
    """live.yml runs, oldest first, as GitHub's API gives them."""
    return lambda root, sha: [{"id": 100 + i, "status": "completed", "conclusion": c, "head_sha": sha,
                               "created_at": f"2026-12-07T10:0{i}:00Z", "html_url": f"https://github.invalid/r/{100 + i}"}
                              for i, c in enumerate(conclusions)]


def log_tier2(root, run_id, sha):
    run_log.append(run_log.from_tier2({"id": run_id, "head_sha": sha, "conclusion": "success",
                                       "created_at": "2026-12-07T10:00:00Z"}, None), root)


def stage_release(root):
    log = root / "docs/history/change-log.md"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("# Change log\n")
    (root / "rig/records").mkdir(parents=True, exist_ok=True)
    (root / "rig/records/x.json").write_text("{}")
    git(root, "add", "docs", "rig/records")


def test_tier_2_refuses_a_failed_run_then_a_missing_one_then_an_unlogged_one_then_passes(repo):
    head = git(repo, "rev-parse", "HEAD")
    tier3(repo, head)
    stage_release(repo)
    failed = release_check.check(repo, runs("success", "failure"))
    assert failed == [f"tier 2: the latest live.yml run 101 (https://github.invalid/r/101) for {head[:12]} concluded failure"]
    missing = release_check.check(repo, runs())
    assert len(missing) == 1 and missing[0].startswith(f"tier 2: no live.yml run for {head[:12]}")
    unlogged = release_check.check(repo, runs("failure", "success"))
    assert unlogged == [f"tier 2: the latest live.yml run 101 (https://github.invalid/r/101) for {head[:12]} passed but is "
                        "not in the test-run log. Record it: `python tests/live/run_log.py tier2 101`"]
    log_tier2(repo, 101, head)
    assert release_check.check(repo, runs("failure", "success")) == []


def test_tier_3_refuses_missing_earlier_unlogged_changed_unclean_and_failed_runs_then_passes(repo):
    earlier = git(repo, "rev-parse", "HEAD")
    tier3(repo, earlier)
    (repo / "src.py").write_text("x = 2\n")
    git(repo, "commit", "-qam", "more work")
    head = git(repo, "rev-parse", "HEAD")
    log_tier2(repo, 100, head)
    ok = runs("success")

    missing = release_check.check(repo, ok)
    assert len(missing) == 1 and f"no tier-3 run for {head[:12]} in the test-run log" in missing[0]
    assert f"the latest logged is tier3-{earlier[:12]}-20261207T202705Z, for another commit" in missing[0]

    unlogged = tier3_report(repo, head, started="2026-12-07T21:00:00+00:00")
    rel = unlogged.relative_to(repo).as_posix()
    assert release_check.check(repo, ok) == [
        f"tier 3: {rel} is not in the test-run log (rig/records/test-runs.jsonl). "
        f"Record it: `python tests/live/run_log.py tier3 {rel}`"]

    run_log.append(run_log.from_tier3(unlogged, repo), repo)
    unlogged.write_text(unlogged.read_text().replace('"m"', '"other"'))
    assert release_check.check(repo, ok) == [
        f"tier 3: tier3-{head[:12]}-20261207T210000Z: its report {rel} has changed since it was logged (sha256 differs)"]

    tier3(repo, head, dirty=True, started="2026-12-07T21:10:00+00:00")
    unclean = release_check.check(repo, ok)
    assert len(unclean) == 1 and "was made from a tree that was not clean" in unclean[0]

    tier3(repo, head, status="failed", started="2026-12-07T21:20:00+00:00")
    assert release_check.check(repo, ok) == [
        f"tier 3: tier3-{head[:12]}-20261207T212000Z says failed (not passed: a01-x)"]

    tier3(repo, head, started="2026-12-07T21:30:00+00:00")
    stage_release(repo)
    assert release_check.check(repo, ok) == []


def test_a_release_that_stages_code_is_refused_naming_the_file(repo):
    head = git(repo, "rev-parse", "HEAD")
    tier3(repo, head)
    log_tier2(repo, 100, head)
    stage_release(repo)
    (repo / "src.py").write_text("x = 3\n")
    git(repo, "add", "src.py")
    assert release_check.check(repo, runs("success")) == [
        "the release commit stages src.py, outside docs/**, rig/records/** and the change log; "
        "commit it with the work first"]


def test_gh_failing_is_a_refusal_that_says_why(repo):
    head = git(repo, "rev-parse", "HEAD")
    tier3(repo, head)

    def broken(root, sha):
        raise LookupError("could not read live.yml's runs through gh: not logged in")
    assert release_check.check(repo, broken) == ["tier 2: could not read live.yml's runs through gh: not logged in"]
